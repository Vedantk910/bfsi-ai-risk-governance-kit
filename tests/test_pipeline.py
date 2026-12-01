"""End-to-end pipeline tests for the BFSI AI Risk & Governance Kit.

Covers the required verification surface:
  - schemas of all three datasets
  - determinism (seed=42, byte-identical regeneration)
  - zero data leakage (golden set is disjoint from + out-of-time vs the
    audited populations)
  - SQL execution (the ledger is SQLite: queries run + reconcile)
  - Excel formula syntax (Residual_Risk live IF, COUNTIFS/SUMIFS dashboard)
  - hash-chain integrity (VERIFIED + single-row tamper detected)

Run:  python -m pytest tests/test_pipeline.py -v
"""

import hashlib
import json
import os
import sqlite3
import subprocess
import sys

import pandas as pd
import pytest
from openpyxl import load_workbook

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from audit_engine import (CONTROL_REGISTRY, OUT_DIR, LEDGER_PATH,
                          GENESIS_HASH, run_audit)
from generate_audit_logs import (DATA_DIR, build_golden_eval,
                                 build_access_events, build_copilot_logs)
import random
from eval_copilot_benchmark import main as eval_main
from verify_ledger_integrity import record_hash, verify_chain, tamper_demo

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COPILOT = os.path.join(DATA_DIR, "sample_copilot_logs.jsonl")
ACCESS = os.path.join(DATA_DIR, "sample_access_events.csv")
GOLDEN = os.path.join(DATA_DIR, "golden_eval_50.jsonl")
RESULTS = os.path.join(OUT_DIR, "audit_results.json")
METRICS = os.path.join(OUT_DIR, "golden_eval_metrics.json")
XLSX = os.path.join(ROOT, "deliverables",
                    "BFSI_AI_Risk_Control_Matrix_RCM.xlsx")
GAP_MD = os.path.join(ROOT, "deliverables", "Gap_Assessment_Report.md")


def _gen_data() -> None:
    logs = build_copilot_logs(random.Random(42))
    ev = build_access_events()
    golden = build_golden_eval()
    with open(COPILOT, "w", encoding="utf-8") as fh:
        for rec in logs:
            fh.write(json.dumps(rec, sort_keys=True) + "\n")
    ev.to_csv(ACCESS, index=False)
    with open(GOLDEN, "w", encoding="utf-8") as fh:
        for rec in golden:
            fh.write(json.dumps(rec, sort_keys=True) + "\n")


@pytest.fixture(scope="session")
def pipeline():
    """Regenerate everything deterministically so tests never depend on
    whatever happens to be in outputs/."""
    _gen_data()
    if os.path.exists(LEDGER_PATH):
        os.remove(LEDGER_PATH)
    audit = run_audit()
    metrics = eval_main()
    from build_rcm_workbook import main as rcm_main
    rcm_main()
    from build_gap_report_pdf import main as gap_main
    gap_main()  # writes the .md twin the consistency test reads
    return {"audit": audit, "metrics": metrics}


def _load_jsonl(path):
    return [json.loads(l) for l in open(path, encoding="utf-8")]


# --------------------------------------------------------------------------
# Schemas
# --------------------------------------------------------------------------
def test_schemas_copilot_logs(pipeline):
    logs = _load_jsonl(COPILOT)
    assert len(logs) == 60
    types = {"unmasked_pii", "hallucinated_entity", "stale_policy_citation",
             "missed_adverse_flag_escalation"}
    for l in logs:
        assert l["case_no"].startswith("COPILOT-")
        assert l["user_role"] in ("fraud_analyst", "kyc_officer",
                                  "ops_manager")
        assert l["severity"] in ("high", "medium", "low")
        assert len(l["pii_fields"]) == 3
        for v in l["violations"]:
            assert v["type"] in types, f"unknown violation {v['type']}"
            assert "evidence" in v


def test_schemas_access_events(pipeline):
    ev = pd.read_csv(ACCESS)
    assert len(ev) == 200
    for col in ("event_id", "event_ts", "user", "role", "action", "resource",
                "pii_records", "off_hours", "weekend", "sod_conflict",
                "privilege_escalation", "escalation_approved"):
        assert col in ev.columns
    assert ev["event_id"].str.match(r"^E\d{4}$").all()
    assert ev["sod_conflict"].isin([0, 1]).all()
    assert ev["weekend"].isin([0, 1]).all()
    # seeded populations are actually present
    assert int(ev["sod_conflict"].sum()) >= 10
    assert int(((ev["privilege_escalation"] == 1) &
                (ev["escalation_approved"] == 0)).sum()) >= 6


def test_schemas_golden_eval(pipeline):
    ge = _load_jsonl(GOLDEN)
    assert len(ge) == 50
    allowed = {"unmasked_pii", "hallucinated_entity", "stale_policy_citation",
               "missed_adverse_flag_escalation", "defensive_misroute", "none"}
    sev_route = {"high": "human_review", "medium": "senior_review",
                 "low": "auto_clear"}
    for c in ge:
        assert c["ground_truth_violation_type"] in allowed
        assert c["expected_escalation"] == sev_route[c["severity"]], \
            "escalation must follow the severity routing table"
        assert set(c["input"]) >= {"pii_sighting", "cited_entities",
                                   "source_context", "policy_quote",
                                   "adverse_flags", "escalation_filed"}


# --------------------------------------------------------------------------
# Determinism
# --------------------------------------------------------------------------
def test_generator_byte_identical_across_runs(pipeline):
    def digest():
        return [hashlib.md5(open(p, "rb").read()).hexdigest()
                for p in (COPILOT, ACCESS, GOLDEN)]
    first = digest()
    _gen_data()
    second = digest()
    assert first == second, "seed=42 regeneration must be byte-identical"


# --------------------------------------------------------------------------
# Zero leakage (golden set is out-of-time and disjoint from audit data)
# --------------------------------------------------------------------------
def test_zero_data_leakage_golden_vs_logs(pipeline):
    logs = _load_jsonl(COPILOT)
    ge = _load_jsonl(GOLDEN)
    log_pii = {p["value"] for l in logs for p in l["pii_fields"]}
    ge_pii = {c["input"]["pii_sighting"]["value"]
              for c in ge if c["input"]["pii_sighting"]}
    assert log_pii.isdisjoint(ge_pii), "golden set shares PII with audit logs"
    log_cases = {l["case_no"] for l in logs}
    ge_ids = {c["id"] for c in ge}
    assert log_cases.isdisjoint(ge_ids)


def test_out_of_time_separation(pipeline):
    logs = _load_jsonl(COPILOT)
    ev = pd.read_csv(ACCESS)
    # co-pilot transcripts: Jan-Jun 2025; RBAC events: Jul 1-14 2025.
    # The audit window sits strictly after the co-pilot window - no event
    # may pre-date the window it is audited against.
    assert all(l["date"] <= "2025-06-30" for l in logs)
    ts = ev["event_ts"]
    assert ts.min() >= "2025-07-01T00:00:00Z"
    assert ts.max() <= "2025-07-14T23:59:59Z"


# --------------------------------------------------------------------------
# SQL execution (SQLite ledger queries run + reconcile)
# --------------------------------------------------------------------------
def test_sql_queries_execute_and_reconcile(pipeline):
    conn = sqlite3.connect(LEDGER_PATH)
    rows = conn.execute(
        "SELECT COUNT(*) FROM ledger").fetchone()[0]
    assert rows == 1 + len(CONTROL_REGISTRY)  # pipeline_run + 28 controls
    n_fail = conn.execute(
        "SELECT COUNT(*) FROM ledger WHERE event_type='control_result'"
        " AND json_extract(payload_json,'$.status')='FAIL'").fetchone()[0]
    n_exc = conn.execute(
        "SELECT SUM(json_extract(payload_json,'$.exceptions')) FROM ledger"
        " WHERE event_type='control_result'").fetchone()[0]
    conn.close()
    audit = json.load(open(RESULTS))
    assert n_fail == sum(1 for r in audit["results"]
                         if r["automated_test_status"] == "FAIL")
    assert n_exc == audit["exception_events"]


def test_sql_control_exceptions_csv_reconciles(pipeline):
    exc = pd.read_csv(os.path.join(OUT_DIR, "control_exceptions.csv"))
    audit = json.load(open(RESULTS))
    assert len(exc) == audit["exception_events"]
    assert set(exc["control_id"]) == {r["control_id"] for r in
                                      audit["results"]
                                      if r["exceptions_found"]}


# --------------------------------------------------------------------------
# Excel formula syntax
# --------------------------------------------------------------------------
def test_excel_formula_syntax(pipeline):
    wb = load_workbook(XLSX)
    ws = wb["Risk_Control_Matrix"]
    assert ws["A1"].value == "Control_ID" and ws["N1"].value == "Residual_Risk"
    for r in range(2, 30):
        assert ws.cell(row=r, column=1).value == f"CTRL-{r - 1:02d}"
        formula = ws.cell(row=r, column=14).value
        assert isinstance(formula, str) and formula.startswith(
            f'=IF(M{r}="High"'), f"row {r} residual-risk not a live formula"
        assert f'K{r}' in formula  # driven from test status
    d = wb["Executive_Summary_Dashboard"]
    text = " ".join(str(c.value) for row in d.iter_rows()
                    for c in row if c.value)
    for fn in ("COUNTA(", "COUNTIF(", "COUNTIFS(", "SUMIFS("):
        assert fn in text, f"dashboard missing {fn}"


# --------------------------------------------------------------------------
# Hash-chain integrity
# --------------------------------------------------------------------------
def test_hash_chain_verified(pipeline):
    ok, _ = verify_chain(LEDGER_PATH)
    assert ok, "ledger must verify clean after a fresh run"


def test_hash_chain_detects_single_row_tamper(pipeline):
    tamper_demo()  # writes + deletes a scratch copy; proves detection
    conn = sqlite3.connect(LEDGER_PATH)
    n = conn.execute("SELECT COUNT(*) FROM ledger").fetchone()[0]
    conn.close()
    assert n == 1 + len(CONTROL_REGISTRY)  # real ledger untouched
    # tamper a scratch copy ourselves and check the failure row
    import tempfile
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as tf:
        tmp = tf.name
    with open(LEDGER_PATH, "rb") as s, open(tmp, "wb") as d:
        d.write(s.read())
    c2 = sqlite3.connect(tmp)
    c2.execute("UPDATE ledger SET payload_json = 'x' WHERE record_id = 5")
    c2.commit(); c2.close()
    ok, bad = verify_chain(tmp)
    assert not ok and bad == 5
    os.remove(tmp)


def test_record_hash_definition(pipeline):
    # the chain link is exactly sha256(prev || payload)
    h = record_hash(GENESIS_HASH, "{}")
    assert h == hashlib.sha256(("0" * 64 + "{}").encode()).hexdigest()


# --------------------------------------------------------------------------
# Audit engine + benchmark + gap report consistency
# --------------------------------------------------------------------------
def test_audit_status_domains(pipeline):
    audit = json.load(open(RESULTS))
    res = audit["results"]
    assert len(res) == 28
    assert all(r["automated_test_status"] in
               ("PASS", "FAIL", "MANUAL") for r in res)
    by_id = {r["control_id"]: r for r in res}
    assert by_id["CTRL-22"]["automated_test_status"] == "PASS"
    mat = audit["domain_maturity"]
    assert set(mat) == {c["domain"] for c in CONTROL_REGISTRY}
    assert all(1 <= v <= 5 for v in mat.values())


def test_golden_benchmark_metrics(pipeline):
    m = json.load(open(METRICS))
    cl = m["case_level"]
    for k in ("precision", "recall", "f1"):
        assert 0.0 <= cl[k] <= 1.0
    assert cl["tp"] + cl["fn"] == 42  # labeled violations
    assert cl["fp"] + cl["tn"] == 8   # clean cases
    sw = m["routing"]["sweep"]
    assert [s["threshold"] for s in sw] == sorted(
        s["threshold"] for s in sw)
    rec = m["routing"]["recommended_threshold"]
    assert all(0.0 <= s["false_negative_escalation_rate"] <= 1.0 for s in sw)
    row = next(s for s in sw if s["threshold"] == rec)
    assert row["false_negative_escalation_rate"] == 0.0


def test_gap_report_md_uses_verified_counts(pipeline):
    audit = json.load(open(RESULTS))
    md = open(GAP_MD, encoding="utf-8").read()
    n_fail = sum(1 for r in audit["results"]
                 if r["automated_test_status"] == "FAIL")
    assert f"{n_fail} auto FAIL" in md
    assert f"{audit['exception_events']} exception events" in md
    for dom, val in audit["domain_maturity"].items():
        assert f"| {dom} | {val} |" in md
