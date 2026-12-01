"""EXERCISE 03 - Residual-risk rollup (subtle bug)

Reads outputs/audit_results.json and rolls each control's residual risk up
from Inherent_Risk + Automated_Test_Status, then prints the count of
residual-HIGH controls per domain.

Intended semantics (must match the RCM workbook's live formula):
    High   inherent + FAIL   -> High
    High   inherent + MANUAL -> Medium
    High   inherent + PASS   -> Low
    Medium inherent + FAIL   -> Medium
    Medium inherent + else   -> Low
    Low    inherent          -> Low

Run:  python exercises/03_broken_residual_risk.py
"""
import json
import os
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = os.path.join(ROOT, "outputs", "audit_results.json")


def residual(inherent: str, status: str) -> str:
    """Return residual risk given inherent risk and test status."""
    if inherent == "High":
        # BUG: a control that is still MANUAL should land at Medium, but this
        # returns Low for any non-FAIL status.
        return "High" if status == "FAIL" else "Low"
    if inherent == "Medium":
        return "Medium" if status == "FAIL" else "Low"
    return "Low"


def main():
    data = json.load(open(RESULTS, encoding="utf-8"))
    dist = Counter()
    for r in data["results"]:
        dist[residual(r["inherent_risk"], r["automated_test_status"])] += 1
    print("residual distribution:", {k: dist.get(k, 0)
                                     for k in ("High", "Medium", "Low")})


if __name__ == "__main__":
    main()
