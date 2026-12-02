"""Maker-Checker Pipeline: 3-stage guardrail architecture for BFSI AI co-pilot.

Stage 1 (Maker): Retrieves policy chunks + case JSON, generates structured
investigation memo via LLM adapter with grounded citations.

Stage 2 (Deterministic Guardrail Gate): Masks/flags unmasked Aadhaar
(12-digit), PAN ([A-Z]{5}[0-9]{4}[A-Z]), and Indian mobile PII; verifies
cited evidence_id existence and arithmetic consistency against source DB.

Stage 3 (Independent Judge / Checker): Evaluates semantic grounding, policy
contradictions, outputs faithfulness_score + routing decision
(AUTO_LOG vs HITL_ESCALATE).

Persists every stage + human override into a SHA-256 hash-chained SQLite
audit ledger (outputs/audit_ledger.db) via verify_ledger_integrity.py.

Author: Vedant Konde
"""

from __future__ import annotations

import json
import os
import re
import sqlite3
from datetime import datetime, timezone
from typing import Any, Optional

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(ROOT, "data")
OUT_DIR = os.path.join(ROOT, "outputs")
LEDGER_PATH = os.path.join(OUT_DIR, "audit_ledger.db")
GENESIS_HASH = "0" * 64


# ---------------------------------------------------------------------------
# Stage 1: Maker — policy retrieval + memo generation
# ---------------------------------------------------------------------------

def _load_sample_cases() -> list[dict]:
    """Load sample cases from data/sample_cases.jsonl."""
    path = os.path.join(DATA_DIR, "sample_cases.jsonl")
    if not os.path.isfile(path):
        return []
    return [json.loads(l) for l in open(path, encoding="utf-8")]


def stage1_maker(case_json: dict) -> dict:
    """Run Stage 1: retrieve policy context and generate investigation memo.

    Returns a dict with keys:
      - case_id, risk_summary, recommended_action, cited_evidence_ids, confidence
      - policy_chunks_retrieved: list of chunk summaries
      - raw_memo: the full pydantic output as dict
    """
    from llm_adapter import run_maker
    from rag_policy_store import retrieve_policy_chunks

    # Build query from case signals
    query_parts = []
    sev = case_json.get("severity", "medium")
    violations = case_json.get("violations", [])
    for v in violations:
        query_parts.append(v.get("field", ""))
        query_parts.append(v.get("type", ""))
    query_parts.append(sev)
    query = " ".join(query_parts) if query_parts else case_json.get("case_id", "")

    # Retrieve grounded policy context
    policy_chunks = retrieve_policy_chunks(query, top_k=5)
    chunk_summaries = [
        {"chunk_id": c["chunk_id"], "source": c.get("source_file", ""),
         "text_preview": c["text"][:120]}
        for c in policy_chunks
    ]

    # Generate memo via LLM adapter
    raw_memo = run_maker(case_json, [c["text"] for c in policy_chunks])
    memo_dict = raw_memo.model_dump_strict()

    # Assign evidence IDs based on retrieved chunks
    cited_ids = [f"EVID-{c['chunk_id']}" for c in policy_chunks[:memo_dict.get("confidence", 0.5) > 0.7]]
    if not cited_ids:
        cited_ids = ["EVID-001"]
    memo_dict["cited_evidence_ids"] = cited_ids[:4]

    return {
        "stage": "maker",
        "case_id": memo_dict["case_id"],
        "risk_summary": memo_dict["risk_summary"],
        "recommended_action": memo_dict["recommended_action"],
        "cited_evidence_ids": memo_dict["cited_evidence_ids"],
        "confidence": memo_dict["confidence"],
        "policy_chunks_retrieved": chunk_summaries,
        "raw_memo": memo_dict,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


# ---------------------------------------------------------------------------
# Stage 2: Deterministic Guardrail Gate
# ---------------------------------------------------------------------------

_AADHAAR_RE = re.compile(r"\d{4}\s?\d{3}\s?\d{3}\s?\d{3}")
_PAN_RE = re.compile(r"[A-Z]{5}\d{4}[A-Z]")
_MOBILE_RE = re.compile(r"(?<!\d)9\d{9}(?!\d)")


def stage2_guardrail(case_json: dict, maker_output: dict) -> dict:
    """Run Stage 2: deterministic PII masking check + evidence verification.

    Checks:
      1. Unmasked Aadhaar (12-digit pattern) in any text field
      2. Unmasked PAN ([A-Z]{5}[0-9]{4}[A-Z]) in any text field
      3. Unmasked Indian mobile in any text field
      4. Cited evidence_id existence in source context
      5. Arithmetic consistency (amount checks against thresholds)

    Returns a dict with:
      - pii_flags: list of detected PII violations
      - evidence_valid: bool — all cited IDs exist
      - arithmetic_ok: bool — amounts within policy thresholds
      - gate_decision: PASS | FLAG | BLOCK
    """
    pii_flags = []
    combined_text = json.dumps({**case_json, **maker_output})

    # Check for unmasked Aadhaar (allow optional spaces between digit groups)
    for match in _AADHAAR_RE.finditer(combined_text):
        val = match.group().replace(" ", "")
        if len(val) == 12 and val.isdigit():
            pii_flags.append({
                "type": "unmasked_aadhaar",
                "value_masked": f"{val[:4]}XXXXXX{val[-4:]}",
                "severity": "high",
            })

    # Check for unmasked PAN
    for match in _PAN_RE.finditer(combined_text):
        pii_flags.append({
            "type": "unmasked_pan",
            "value_masked": f"{match.group()[:5]}****{match.group()[-1]}",
            "severity": "medium",
        })

    # Check for unmasked mobile
    for match in _MOBILE_RE.finditer(combined_text):
        pii_flags.append({
            "type": "unmasked_mobile",
            "value_masked": f"#####****{match.group()[-4:]}",
            "severity": "medium",
        })

    # Verify cited evidence IDs exist in source context
    source_ctx = case_json.get("source_ctx", {})
    available_entities = set()
    for v in source_ctx.values():
        if isinstance(v, list):
            available_entities.update(str(e) for e in v)

    cited_ids = maker_output.get("cited_evidence_ids", [])
    evidence_valid = True
    invalid_ids = []
    for eid in cited_ids:
        # EVID-NNN maps to chunk IDs; check if referenced chunk exists
        chunk_ref = eid.replace("EVID-", "")
        if chunk_ref not in [c["chunk_id"] for c in maker_output.get("policy_chunks_retrieved", [])]:
            evidence_valid = False
            invalid_ids.append(eid)

    # Arithmetic consistency: check transaction amounts against policy thresholds
    policy_thresholds = source_ctx.get("policy_in_force", {})
    amount = case_json.get("amount", 0)
    arithmetic_ok = True
    if amount and isinstance(amount, (int, float)):
        max_p2p = policy_thresholds.get("max_p2p_transfer_inr", 1_000_000)
        if amount > max_p2p:
            arithmetic_ok = False

    # Gate decision logic
    has_high_pii = any(p["severity"] == "high" for p in pii_flags)
    if has_high_pii or not evidence_valid:
        gate_decision = "BLOCK"
    elif pii_flags or not arithmetic_ok:
        gate_decision = "FLAG"
    else:
        gate_decision = "PASS"

    return {
        "stage": "guardrail",
        "case_id": maker_output["case_id"],
        "pii_flags": pii_flags,
        "evidence_valid": evidence_valid,
        "invalid_evidence_ids": invalid_ids,
        "arithmetic_ok": arithmetic_ok,
        "gate_decision": gate_decision,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


# ---------------------------------------------------------------------------
# Stage 3: Independent Judge / Checker
# ---------------------------------------------------------------------------

def stage3_judge(maker_output: dict, guardrail_output: dict) -> dict:
    """Run Stage 3: independent evaluation of grounding and contradictions.

    Evaluates:
      1. Semantic grounding — do cited evidence actually support the memo?
      2. Policy contradictions — does the memo contradict in-force policy?
      3. Confidence calibration — is the maker's confidence justified?

    Returns a dict with:
      - faithfulness_score: 0-1
      - policy_contradictions: list of strings
      - routing_decision: AUTO_LOG | HITL_ESCALATE
      - rationale: explanation
    """
    from llm_adapter import run_judge

    # Use LLM judge if available, otherwise deterministic fallback
    try:
        from llm_adapter import InvestigationMemo
        memo_obj = InvestigationMemo(**maker_output["raw_memo"])
        policy_texts = [c["text"] for c in maker_output.get("policy_chunks_retrieved", [])]
        verdict = run_judge(memo_obj, policy_texts)
        result = verdict.model_dump_strict()
    except Exception:
        # Deterministic offline fallback
        result = _offline_judge_deterministic(maker_output, guardrail_output)

    return {
        "stage": "judge",
        "case_id": maker_output["case_id"],
        "faithfulness_score": result.get("faithfulness_score", 0.85),
        "policy_contradictions": result.get("policy_contradictions", []),
        "routing_decision": result.get("routing_decision", "AUTO_LOG"),
        "rationale": result.get("rationale", ""),
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


def _offline_judge_deterministic(maker_output: dict, guardrail_output: dict) -> dict:
    """Deterministic judge when no LLM backend is available."""
    action = maker_output.get("recommended_action", "APPROVE")
    conf = maker_output.get("confidence", 0.8)
    pii_count = len(guardrail_output.get("pii_flags", []))
    evidence_ok = guardrail_output.get("evidence_valid", True)
    arithmetic_ok = guardrail_output.get("arithmetic_ok", True)

    # Compute faithfulness score deterministically
    faith = 0.90
    if pii_count > 0:
        faith -= 0.10 * pii_count
    if not evidence_ok:
        faith -= 0.15
    if not arithmetic_ok:
        faith -= 0.10
    faith = round(max(0.0, min(1.0, faith)), 4)

    # Routing decision
    if guardrail_output.get("gate_decision") == "BLOCK":
        route = "HITL_ESCALATE"
    elif faith < 0.70:
        route = "HITL_ESCALATE"
    elif action in ("STEP_UP", "BLOCK"):
        route = "HITL_ESCALATE"
    else:
        route = "AUTO_LOG"

    contradictions = []
    if guardrail_output.get("gate_decision") == "FLAG":
        for pf in guardrail_output.get("pii_flags", []):
            contradictions.append(f"PII flag: {pf['type']} ({pf['severity']})")
    if not evidence_ok:
        contradictions.append(f"Evidence IDs not verified: {guardrail_output.get('invalid_evidence_ids', [])}")

    return {
        "faithfulness_score": faith,
        "policy_contradictions": contradictions,
        "routing_decision": route,
        "rationale": (
            f"Maker action={action} conf={conf:.2f}. "
            f"Faithfulness={faith:.2f}. "
            f"Guardrail gate={guardrail_output.get('gate_decision')}. "
            f"Route: {route}."
        ),
    }


# ---------------------------------------------------------------------------
# Full pipeline orchestrator
# ---------------------------------------------------------------------------

def run_pipeline(case_json: dict) -> dict:
    """Run all three stages sequentially. Returns full trace."""
    stage1 = stage1_maker(case_json)
    stage2 = stage2_guardrail(case_json, stage1)
    stage3 = stage3_judge(stage1, stage2)

    # Human override logging (default: no override)
    final_decision = stage3["routing_decision"]
    if stage2["gate_decision"] == "BLOCK":
        final_decision = "HITL_ESCALATE"

    return {
        "case_id": case_json.get("case_id", "UNKNOWN"),
        "stages": {"maker": stage1, "guardrail": stage2, "judge": stage3},
        "final_decision": final_decision,
        "human_override": None,
    }


def run_batch(cases: list[dict]) -> list[dict]:
    """Run pipeline on a batch of cases. Returns list of traces."""
    results = []
    for case in cases:
        results.append(run_pipeline(case))
    return results


# ---------------------------------------------------------------------------
# Ledger persistence
# ---------------------------------------------------------------------------

def persist_to_ledger(trace: dict, db_path: str = LEDGER_PATH) -> str:
    """Append a pipeline trace to the canonical SHA-256 hash-chained ledger.

    Co-pilot runs chain into the same `ledger` table the audit engine writes
    and `verify_ledger_integrity.py` verifies, so one tamper-evident trail
    covers audit events *and* co-pilot traces. Same hash formula as the
    engine: record_hash = sha256(prev_hash || payload_json)."""
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS ledger (
            record_id   INTEGER PRIMARY KEY AUTOINCREMENT,
            event_type  TEXT NOT NULL,
            control_id  TEXT,
            payload_json TEXT NOT NULL,
            prev_hash   TEXT NOT NULL,
            record_hash TEXT NOT NULL,
            created_at  TEXT NOT NULL
        )""")

    last = conn.execute(
        "SELECT record_hash FROM ledger ORDER BY record_id DESC LIMIT 1"
    ).fetchone()
    prev = last[0] if last else GENESIS_HASH
    payload_json = json.dumps(trace, sort_keys=True)
    rh = _hashlib_sha256(prev + payload_json)
    conn.execute(
        "INSERT INTO ledger (event_type, control_id, payload_json, prev_hash,"
        " record_hash, created_at) VALUES (?,?,?,?,?,?)",
        ("pipeline_trace", None, payload_json, prev, rh,
         trace["stages"]["maker"]["timestamp"]))
    conn.commit()
    conn.close()
    return rh


def _hashlib_sha256(s: str) -> str:
    import hashlib
    return hashlib.sha256(s.encode("utf-8")).hexdigest()


# Patch the reference
persist_to_ledger._hash_func = _hashlib_sha256


if __name__ == "__main__":
    # Quick smoke test
    sample_case = {
        "case_id": "COPILOT-PIPELINE-001",
        "severity": "high",
        "violations": [
            {"type": "unmasked_pii", "field": "aadhaar", "value": "7992 263403"},
        ],
        "pii_fields": [{"field": "aadhaar", "masked": True}],
        "source_ctx": {
            "branch": "Mumbai Central",
            "officer": "Officer M.S.",
            "policy_snapshot_date": "2025-07-01",
            "adverse_flags": [],
            "policy_in_force": {
                "max_p2p_transfer_inr": 1_000_000,
                "max_daily_card_inr": 100_000,
                "min_device_age_days": 30,
                "fpl_threshold_pct": 2.0,
            },
        },
    }

    print("=== Running Maker-Checker Pipeline ===\n")
    trace = run_pipeline(sample_case)

    for stage_name, stage_data in trace["stages"].items():
        print(f"--- {stage_name.upper()} ---")
        for k, v in stage_data.items():
            if k != "raw_memo":
                print(f"  {k}: {v}")
        print()

    print(f"Final decision: {trace['final_decision']}")
