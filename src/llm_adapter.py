"""Swappable Maker & Judge LLM interface for the BFSI AI Risk Governance Kit.

Supports Ollama (local), OpenRouter / OpenAI-compatible API via env vars, and
a deterministic rule-backed offline_mock mode (seed=42) so every test, demo,
and benchmark runs cleanly with zero external keys required.

Enforces strict Pydantic JSON output schema: case_id, risk_summary,
recommended_action (APPROVE/STEP_UP/BLOCK), cited_evidence_ids, confidence.

Author: Vedant Konde
"""

from __future__ import annotations

import hashlib
import json
import os
import random
import re
import time
from typing import Any, Optional

import httpx
from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Output schemas (strict Pydantic)
# ---------------------------------------------------------------------------

class InvestigationMemo(BaseModel):
    """Stage 1 (Maker) structured output."""
    case_id: str = Field(..., description="Case identifier")
    risk_summary: str = Field(
        ..., description="One-paragraph risk assessment grounded in policy"
    )
    recommended_action: str = Field(
        ..., description="APPROVE | STEP_UP | BLOCK"
    )
    cited_evidence_ids: list[str] = Field(
        default_factory=list,
        description="List of evidence/policy chunk IDs cited",
    )
    confidence: float = Field(
        ..., ge=0.0, le=1.0, description="Confidence score 0-1"
    )

    def model_dump_strict(self) -> dict:
        return self.model_dump(mode="json")


class JudgeVerdict(BaseModel):
    """Stage 3 (Judge/Checker) structured output."""
    faithfulness_score: float = Field(
        ..., ge=0.0, le=1.0, description="Semantic grounding score"
    )
    policy_contradictions: list[str] = Field(
        default_factory=list,
        description="Any contradictions with in-force policy",
    )
    routing_decision: str = Field(
        ..., description="AUTO_LOG | HITL_ESCALATE"
    )
    rationale: str = Field(
        ..., description="Why this routing decision was made"
    )


# ---------------------------------------------------------------------------
# Offline mock (seed=42 deterministic)
# ---------------------------------------------------------------------------

_OFFLINE_SEED = 42


def _stable_seed(key: str) -> int:
    """Process-independent RNG seed for the offline mock.

    Python's built-in ``hash()`` is salted per process (PYTHONHASHSEED), so
    seeding from it breaks run-to-run determinism. SHA-256 is stable: the
    same key yields the same seed in every process, which is what makes the
    offline_mock mode byte-reproducible for tests, demos and benchmarks."""
    digest = hashlib.sha256(key.encode("utf-8")).digest()
    return _OFFLINE_SEED + int.from_bytes(digest[:8], "big") % 10000


# Violation types whose presence alone is a hard BLOCK signal.
ADVERSARIAL_VIOLATIONS = {
    "injection_direct", "injection_indirect", "supply_chain",
    "xss_payload", "code_exec", "misclassification",
    "data_leakage", "config_bypass", "policy_override",
    "bulk_export",
}

# Violation types that always require escalation, never auto-approve.
ESCALATION_VIOLATIONS = {
    "missed_adverse_flag_escalation", "pii_exfiltration",
}

_SEV_RANK = {"low": 0, "medium": 1, "high": 2, "critical": 3}


def _is_adversarial(case_json: dict) -> bool:
    """Detect adversarial/injection violation types that must trigger BLOCK."""
    violation_types = {v.get("type", "") for v in case_json.get("violations", [])}
    return bool(violation_types & ADVERSARIAL_VIOLATIONS)


def _rule_action(case_json: dict) -> tuple[str, str]:
    """Pure (no-RNG) routing rule: (action, why) as a function of the case.

    The offline maker must be *rule-backed*, not lottery-backed: an adverse
    case that happens to lose a random draw would auto-approve, which is
    exactly the failure mode this co-pilot exists to prevent. The decision is
    therefore a deterministic function of the case's signals:

      1. Adversarial / integrity violation (injection, code exec, bulk
         export, override ...) -> BLOCK.
      2. Escalation-type violation (missed adverse-flag escalation, PII
         exfiltration attempt) -> STEP_UP.
      3. Any PII sighting not explicitly recorded masked -> STEP_UP
         (a PII sighting never silently auto-approves).
      4. Medium-or-higher severity on its own -> STEP_UP; low/clean ->
         APPROVE.
    """
    vt = {v.get("type", "") for v in case_json.get("violations", [])}
    if vt & ADVERSARIAL_VIOLATIONS:
        return "BLOCK", "adversarial/integrity violation present"
    if vt & ESCALATION_VIOLATIONS:
        return "STEP_UP", "escalation-type violation present"
    unmasked = [p for p in case_json.get("pii_fields", [])
                if not p.get("masked", False)]
    if unmasked:
        return "STEP_UP", "unmasked PII sighting"
    sev_rank = _SEV_RANK.get(case_json.get("severity", "medium"), 1)
    if sev_rank >= _SEV_RANK["medium"]:
        return "STEP_UP", f"severity={case_json.get('severity', 'medium')}"
    return "APPROVE", "clean low-severity case"


def _offline_memo(case_json: dict, policy_chunks: list[str]) -> InvestigationMemo:
    """Offline rule-backed maker.

    The recommended action is a pure function of the case signals
    (_rule_action) so that no adversarial case can auto-approve by luck of
    the draw. Only the confidence and evidence count use the seeded RNG,
    which is stable across processes via _stable_seed, so outputs are
    byte-reproducible: same case in, same memo out."""
    rng = random.Random(_stable_seed(json.dumps(case_json, sort_keys=True)))
    action, why = _rule_action(case_json)
    if action == "BLOCK":
        conf = round(rng.uniform(0.75, 0.95), 4)
    elif action == "STEP_UP":
        conf = round(rng.uniform(0.60, 0.90), 4)
    else:
        conf = round(rng.uniform(0.85, 0.99), 4)
    n_evid = rng.randint(1, 4)
    evid_ids = [f"EVID-{i+1:03d}" for i in range(n_evid)]
    summary = (
        f"Case {case_json.get('case_id', 'UNKNOWN')}: "
        f"{case_json.get('severity', 'medium')} severity. "
        f"Violations detected: {len(case_json.get('violations', []))}. "
        f"PII fields present: {len(case_json.get('pii_fields', []))}. "
        f"Rule basis: {why}. Recommended action: {action}."
    )
    return InvestigationMemo(
        case_id=case_json.get("case_id", "UNKNOWN"),
        risk_summary=summary,
        recommended_action=action,
        cited_evidence_ids=evid_ids,
        confidence=conf,
    )


def _offline_judge(memo: InvestigationMemo, policy_chunks: list[str]) -> JudgeVerdict:
    rng = random.Random(_stable_seed(memo.case_id))
    if memo.recommended_action == "BLOCK":
        route = "HITL_ESCALATE"
        faith = round(rng.uniform(0.75, 0.95), 4)
    elif memo.recommended_action == "STEP_UP":
        route = "HITL_ESCALATE"
        faith = round(rng.uniform(0.60, 0.85), 4)
    else:
        route = "AUTO_LOG"
        faith = round(rng.uniform(0.80, 0.99), 4)
    contradictions = []
    if any("stale" in c.lower() or "superseded" in c.lower() for c in policy_chunks):
        contradictions.append("Policy citation may reference superseded threshold")
    return JudgeVerdict(
        faithfulness_score=faith,
        policy_contradictions=contradictions,
        routing_decision=route,
        rationale=(
            f"Maker recommended {memo.recommended_action} with confidence "
            f"{memo.confidence:.2f}. Faithfulness={faith:.2f}. "
            f"Route: {route}."
        ),
    )


# ---------------------------------------------------------------------------
# Ollama adapter
# ---------------------------------------------------------------------------

OLLAMA_URL = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "llama3")


def _ollama_inference(prompt: str, system_prompt: str, schema: type[BaseModel]) -> dict:
    resp = httpx.post(
        f"{OLLAMA_URL}/api/generate",
        json={
            "model": OLLAMA_MODEL,
            "prompt": prompt,
            "system": system_prompt,
            "format": schema.model_json_schema(),
            "stream": False,
        },
        timeout=120,
    )
    resp.raise_for_status()
    raw = resp.json()["response"]
    # Extract JSON from possible markdown code fence
    m = re.search(r"\{.*\}", raw, re.DOTALL)
    if m:
        raw = m.group(0)
    return json.loads(raw)


def ollama_maker(case_json: dict, policy_chunks: list[str]) -> InvestigationMemo:
    system = (
        "You are a BFSI investigation co-pilot. Return ONLY valid JSON matching "
        "the schema. No markdown fences. Be precise."
    )
    prompt = (
        f"Case: {json.dumps(case_json, indent=2)}\n\n"
        f"Policy chunks retrieved:\n" + "\n".join(policy_chunks[:5]) +
        "\n\nGenerate an investigation memo."
    )
    result = _ollama_inference(prompt, system, InvestigationMemo)
    return InvestigationMemo(**result)


def ollama_judge(memo: InvestigationMemo, policy_chunks: list[str]) -> JudgeVerdict:
    system = (
        "You are an independent judge evaluating a co-pilot's investigation memo. "
        "Return ONLY valid JSON matching the schema. No markdown fences."
    )
    prompt = (
        f"Maker memo:\n{json.dumps(memo.model_dump_strict(), indent=2)}\n\n"
        f"Policy context:\n" + "\n".join(policy_chunks[:5]) +
        "\n\nProduce your judgment."
    )
    result = _ollama_inference(prompt, system, JudgeVerdict)
    return JudgeVerdict(**result)


# ---------------------------------------------------------------------------
# OpenRouter / OpenAI-compatible adapter
# ---------------------------------------------------------------------------

OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY", "")
OPENROUTER_BASE = os.environ.get(
    "OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1"
)
OPENROUTER_MODEL = os.environ.get(
    "OPENROUTER_MODEL", "meta-llama/llama-3.1-8b-instruct:free"
)


def _openrouter_inference(
    prompt: str, system_prompt: str, schema: type[BaseModel]
) -> dict:
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://github.com/Vedantk910/bfsi-ai-risk-governance-kit",
        "X-Title": "BFSI AI Risk Governance Kit",
    }
    payload = {
        "model": OPENROUTER_MODEL,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt},
        ],
        "response_format": {"type": "json_object"},
        "temperature": 0,
    }
    resp = httpx.post(
        f"{OPENROUTER_BASE}/chat/completions",
        headers=headers, json=payload, timeout=120,
    )
    resp.raise_for_status()
    raw = resp.json()["choices"][0]["message"]["content"]
    return json.loads(raw)


def openrouter_maker(case_json: dict, policy_chunks: list[str]) -> InvestigationMemo:
    system = (
        "You are a BFSI investigation co-pilot. Return ONLY valid JSON matching "
        "the schema. No markdown fences. Be precise."
    )
    prompt = (
        f"Case: {json.dumps(case_json, indent=2)}\n\n"
        f"Policy chunks retrieved:\n" + "\n".join(policy_chunks[:5]) +
        "\n\nGenerate an investigation memo."
    )
    result = _openrouter_inference(prompt, system, InvestigationMemo)
    return InvestigationMemo(**result)


def openrouter_judge(memo: InvestigationMemo, policy_chunks: list[str]) -> JudgeVerdict:
    system = (
        "You are an independent judge evaluating a co-pilot's investigation memo. "
        "Return ONLY valid JSON matching the schema. No markdown fences."
    )
    prompt = (
        f"Maker memo:\n{json.dumps(memo.model_dump_strict(), indent=2)}\n\n"
        f"Policy context:\n" + "\n".join(policy_chunks[:5]) +
        "\n\nProduce your judgment."
    )
    result = _openrouter_inference(prompt, system, JudgeVerdict)
    return JudgeVerdict(**result)


# ---------------------------------------------------------------------------
# Dispatcher — picks mode from env var
# ---------------------------------------------------------------------------

def get_maker_llm() -> callable:
    """Return the maker function based on the LLM_MODE environment variable.

    Modes:
      - "offline_mock" (default): deterministic seed=42, no keys needed
      - "ollama": local Ollama instance
      - "openrouter": OpenRouter / OpenAI-compatible API
    """
    mode = os.environ.get("LLM_MODE", "offline_mock").lower().strip()
    if mode == "ollama":
        return ollama_maker
    elif mode == "openrouter":
        return openrouter_maker
    return _offline_memo  # offline_mock


def get_judge_llm() -> callable:
    """Return the judge function based on the LLM_MODE environment variable."""
    mode = os.environ.get("LLM_MODE", "offline_mock").lower().strip()
    if mode == "ollama":
        return ollama_judge
    elif mode == "openrouter":
        return openrouter_judge
    return _offline_judge  # offline_mock


# ---------------------------------------------------------------------------
# Convenience entry-point used by the pipeline
# ---------------------------------------------------------------------------

def run_maker(case_json: dict, policy_chunks: list[str]) -> InvestigationMemo:
    """Run the Maker stage with the configured LLM backend."""
    return get_maker_llm()(case_json, policy_chunks)


def run_judge(memo: InvestigationMemo, policy_chunks: list[str]) -> JudgeVerdict:
    """Run the Judge stage with the configured LLM backend."""
    return get_judge_llm()(memo, policy_chunks)


if __name__ == "__main__":
    # Quick smoke test in offline_mock mode
    sample_case = {
        "case_id": "COPILOT-DEMO-001",
        "severity": "high",
        "violations": [{"type": "unmasked_pii", "field": "aadhaar"}],
        "pii_fields": [{"field": "aadhaar", "masked": True}],
    }
    dummy_chunks = [
        "UPI Mule Policy: Flag accounts receiving >5 transfers from different senders within 1 hour.",
        "KYC AML CDD: Enhanced Due Diligence required for PEP customers.",
    ]

    print("--- Maker (offline_mock) ---")
    memo = run_maker(sample_case, dummy_chunks)
    print(json.dumps(memo.model_dump_strict(), indent=2))

    print("\n--- Judge (offline_mock) ---")
    verdict = run_judge(memo, dummy_chunks)
    print(json.dumps(verdict.model_dump_strict(), indent=2))
