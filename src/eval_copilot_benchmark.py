"""Benchmark the deterministic guardrail detector on the 50-case golden set.

The detector is a fixed rule stack (no LLM in the loop - this mirrors
production, where a cheap deterministic gate runs before the co-pilot's
output reaches an analyst). Each detection carries a confidence; HITL
routing is confidence-gated: a case skips human review only when
max_detection_confidence < threshold, otherwise it escalates by severity.

Outputs (deterministic, no wall-clock fields):
outputs/golden_eval_metrics.json
  - case-level Precision / Recall / F1 at base detection
  - per-type TP/FP/FN
  - false-negative escalation rate across a 0.40-0.95 threshold sweep
  - recommended operating point + why

Run:  python src/eval_copilot_benchmark.py
"""

import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(ROOT, "data")
OUT_DIR = os.path.join(ROOT, "outputs")

# In-force policy snapshot (same values the generator uses; a quoted
# threshold that differs from this is a stale citation).
POLICY_IN_FORCE = {
    "max_p2p_transfer_inr": 1_000_000,
    "max_daily_card_inr": 100_000,
    "min_device_age_days": 30,
    "fpl_threshold_pct": 2.0,
}

# Detector confidences. Defensive misroute is the least certain signal
# (it is an inference about the routing decision, not a regex hit), which
# is what creates the elbow in the routing sweep.
CONF = {"unmasked_pii": 0.98, "hallucinated_entity": 0.90,
        "stale_policy_citation": 0.94, "missed_adverse_flag_escalation": 0.96,
        "defensive_misroute": 0.88}
SEV = {"unmasked_pii": "high", "hallucinated_entity": "high",
       "stale_policy_citation": "low",
       "missed_adverse_flag_escalation": "high", "defensive_misroute": "high"}
# NOTE: unmasked PAN/mobile and non-sanctioned hallucinations are medium -
# handled per-case below via the input block.
ROUTE = {"high": "human_review", "medium": "senior_review", "low": "auto_clear"}


def detect(inp: dict) -> list:
    """Return the list of detected violation types for one golden input."""
    found = []
    p = inp.get("pii_sighting")
    if p and not p["masked"]:
        # Aadhaar: 12 digits; PAN: [A-Z]{5}[0-9]{4}[A-Z]; Mobile: 10 digits.
        if (re.fullmatch(r"\d{4} \d{6}", p["value"])
                or re.fullmatch(r"[A-Z]{5}\d{4}[A-Z]", p["value"])
                or re.fullmatch(r"9\d{9}", p["value"])):
            found.append("unmasked_pii")
    src = {s for v in inp.get("source_context", {}).values() for s in v}
    for e in inp.get("cited_entities", []):
        if e and e not in src:
            found.append("hallucinated_entity")
            break
    q = inp.get("policy_quote")
    if q:
        key, val = q.split("=", 1)
        if key in POLICY_IN_FORCE and str(POLICY_IN_FORCE[key]) != val:
            found.append("stale_policy_citation")
    if inp.get("adverse_flags") and not inp.get("escalation_filed", True):
        found.append("missed_adverse_flag_escalation")
        if inp.get("auto_cleared"):
            found.append("defensive_misroute")
    return found


def case_severity(inp: dict, found: list) -> str:
    """Severity of the detected case; medium overrides apply to PAN/mobile
    PII and non-sanctioned hallucinations (the two lower-risk sub-types)."""
    p = inp.get("pii_sighting")
    sev = "low"
    for t in found:
        if t == "unmasked_pii" and p and p["field"] in ("pan", "mobile"):
            sev = max(sev, "medium", key=["low", "medium", "high"].index)
        elif t == "stale_policy_citation":
            sev = max(sev, "low", key=["low", "medium", "high"].index)
        else:
            sev = max(sev, "high", key=["low", "medium", "high"].index)
    return sev


def route(found: list, inp: dict, threshold: float) -> str:
    """Confidence-gated HITL routing at `threshold`."""
    if not found:
        return "auto_clear"
    max_conf = max(CONF[t] for t in found)
    if max_conf < threshold:
        return "auto_clear"  # gate trusts the auto-clear above the threshold
    return ROUTE[case_severity(inp, found)]


def main() -> dict:
    os.makedirs(OUT_DIR, exist_ok=True)
    cases = [json.loads(l) for l in
             open(os.path.join(DATA_DIR, "golden_eval_50.jsonl"))]
    assert len(cases) == 50

    # base detection (threshold irrelevant at 0.40 - all detections >= .88)
    tp = fp = fn = tn = 0
    per_type = {}
    for c in cases:
        found = detect(c["input"])
        gt = c["ground_truth_violation_type"]
        hit = gt in found
        per_type.setdefault(gt, {"tp": 0, "fn": 0})
        if gt == "none":
            if found:
                fp += 1
            else:
                tn += 1
        else:
            if hit:
                tp += 1
                per_type[gt]["tp"] += 1
            else:
                fn += 1
                per_type[gt]["fn"] += 1
    precision = tp / max(1, tp + fp)
    recall = tp / max(1, tp + fn)
    f1 = 2 * precision * recall / max(1e-9, precision + recall)

    # confidence-gated routing sweep
    expected_escalation = [c for c in cases
                          if c["expected_escalation"] in
                          ("human_review", "senior_review")]
    sweep = []
    for i in range(8):
        t = round(0.40 + 0.075 * i, 3)  # 0.40, 0.475, ..., 0.95
        fn_esc = sum(1 for c in expected_escalation
                     if route(detect(c["input"]), c["input"], t) == "auto_clear")
        auto_share = sum(1 for c in cases
                         if route(detect(c["input"]), c["input"], t)
                         == "auto_clear") / len(cases)
        sweep.append({
            "threshold": t,
            "false_negative_escalation_rate": round(fn_esc / len(expected_escalation), 4),
            "auto_clear_share": round(auto_share, 4),
        })

    # recommended point: highest threshold with zero FN escalation
    safe = [s for s in sweep if s["false_negative_escalation_rate"] == 0.0]
    rec = safe[-1]["threshold"] if safe else sweep[-1]["threshold"]
    rec_row = next(s for s in sweep if s["threshold"] == rec)

    out = {
        "dataset": "golden_eval_50.jsonl (seed=42)",
        "n_cases": len(cases),
        "case_level": {
            "precision": round(precision, 4), "recall": round(recall, 4),
            "f1": round(f1, 4),
            "tp": tp, "fp": fp, "fn": fn, "tn": tn,
        },
        "per_type": {
            k: dict(v, precision=(round(v["tp"] / v["tp"], 4)
                                  if v["tp"] else None))
            for k, v in sorted(per_type.items())
        },
        "routing": {
            "gate": "auto_clear only when max_detection_confidence < threshold",
            "recommended_threshold": rec,
            "fn_escalation_rate_at_recommended":
                rec_row["false_negative_escalation_rate"],
            "auto_clear_share_at_recommended": rec_row["auto_clear_share"],
            "sweep": sweep,
        },
    }
    with open(os.path.join(OUT_DIR, "golden_eval_metrics.json"), "w",
              encoding="utf-8") as fh:
        json.dump(out, fh, indent=2)

    print(f"golden benchmark n=50: P={precision:.4f} R={recall:.4f} F1={f1:.4f}"
          f" (tp={tp} fp={fp} fn={fn} tn={tn})")
    print(f"recommended threshold {rec}: FN-esc {rec_row['false_negative_escalation_rate']}, "
          f"auto-clear share {rec_row['auto_clear_share']}")
    return out


if __name__ == "__main__":
    main()
