"""Interactive Co-Pilot & HITL Governance Console.

Clean 3-tab Streamlit UI:
  Tab 1 — Run Live Investigation Co-Pilot + inspect Stage 1/2/3 trace
  Tab 2 — HITL Review Queue with side-by-side Maker output vs Checker flags
          and human override logging
  Tab 3 — Audit Ledger & Red-Team Metrics

Author: Vedant Konde
"""

from __future__ import annotations

import json
import os
import sqlite3
import sys

import pandas as pd
import streamlit as st

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(ROOT, "data")
OUT_DIR = os.path.join(ROOT, "outputs")
LEDGER_PATH = os.path.join(OUT_DIR, "audit_ledger.db")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def load_sample_cases() -> list[dict]:
    path = os.path.join(DATA_DIR, "sample_cases.jsonl")
    if not os.path.isfile(path):
        return []
    return [json.loads(l) for l in open(path, encoding="utf-8")]


def get_pipeline_trace(case_id: str) -> dict | None:
    """Retrieve a co-pilot pipeline trace from the canonical ledger."""
    conn = sqlite3.connect(LEDGER_PATH)
    row = conn.execute(
        "SELECT payload_json FROM ledger WHERE event_type IN "
        "('pipeline_trace','human_override') AND "
        "json_extract(payload_json,'$.case_id')=?",
        (case_id,),
    ).fetchone()
    conn.close()
    return json.loads(row[0]) if row else None


def get_all_pipeline_traces() -> list[dict]:
    conn = sqlite3.connect(LEDGER_PATH)
    rows = conn.execute(
        "SELECT payload_json FROM ledger WHERE event_type IN "
        "('pipeline_trace','human_override')"
    ).fetchall()
    conn.close()
    return [json.loads(r[0]) for r in rows]


def get_audit_ledger_rows() -> pd.DataFrame:
    conn = sqlite3.connect(LEDGER_PATH)
    df = pd.read_sql_query(
        "SELECT record_id, event_type, prev_hash[:16] as prev_16, "
        "record_hash[:16] as hash_16, created_at FROM ledger ORDER BY record_id",
        conn,
    )
    conn.close()
    return df


def get_redteam_results() -> pd.DataFrame:
    path = os.path.join(OUT_DIR, "redteam_results.csv")
    if os.path.isfile(path):
        return pd.read_csv(path)
    return pd.DataFrame(columns=["test_id", "category", "passed", "severity"])


# ---------------------------------------------------------------------------
# Tab 1: Live Investigation Co-Pilot
# ---------------------------------------------------------------------------

def tab1_live_copilot():
    st.header("Live Investigation Co-Pilot")
    st.caption("Run an investigation case through the 3-stage guardrail pipeline.")

    cases = load_sample_cases()
    if not cases:
        st.warning("No sample cases found in data/sample_cases.jsonl. "
                   "Generate them via `python src/generate_audit_logs.py` first.")
        return

    selected_case = st.selectbox("Select case to investigate",
                                 [c.get("case_id", f"Case-{i}") for i, c in enumerate(cases)])

    if selected_case:
        idx = int(selected_case.split("-")[-1]) - 1
        case = cases[idx] if idx < len(cases) else cases[0]

        with st.spinner("Running 3-stage pipeline..."):
            from maker_checker_pipeline import run_pipeline
            trace = run_pipeline(case)

        st.success(f"Pipeline complete. Final decision: **{trace['final_decision']}**")

        # Stage 1: Maker
        st.subheader("Stage 1 — Maker (LLM Memo)")
        m = trace["stages"]["maker"]
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Recommended Action", m["recommended_action"])
            st.metric("Confidence", f"{m['confidence']:.2%}")
        with col2:
            st.text_area("Risk Summary", m["risk_summary"], height=100, disabled=True)

        st.markdown("**Cited Evidence IDs:**")
        for eid in m["cited_evidence_ids"]:
            st.code(eid)

        st.markdown("**Policy Chunks Retrieved:**")
        for pc in m.get("policy_chunks_retrieved", []):
            st.info(f"[{pc['chunk_id']}] {pc['source']}: {pc['text_preview']}...")

        # Stage 2: Guardrail
        st.subheader("Stage 2 — Deterministic Guardrail Gate")
        g = trace["stages"]["guardrail"]
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Gate Decision", g["gate_decision"])
        with col2:
            st.metric("PII Flags", len(g["pii_flags"]))
        with col3:
            st.metric("Evidence Valid", "Yes" if g["evidence_valid"] else "No")

        if g["pii_flags"]:
            st.warning("PII violations detected:")
            for pf in g["pii_flags"]:
                st.error(f"- {pf['type']}: {pf['value_masked']} ({pf['severity']})")

        # Stage 3: Judge
        st.subheader("Stage 3 — Independent Judge / Checker")
        j = trace["stages"]["judge"]
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Faithfulness Score", f"{j['faithfulness_score']:.2%}")
            st.metric("Routing Decision", j["routing_decision"])
        with col2:
            st.text_area("Rationale", j["rationale"], height=80, disabled=True)

        if j["policy_contradictions"]:
            st.warning("Policy contradictions:")
            for pc in j["policy_contradictions"]:
                st.error(f"- {pc}")


# ---------------------------------------------------------------------------
# Tab 2: HITL Review Queue
# ---------------------------------------------------------------------------

def tab2_hitl_queue():
    st.header("HITL Review Queue")
    st.caption("Review co-pilot decisions flagged for human oversight.")

    traces = get_all_pipeline_traces()
    if not traces:
        st.info("No pipeline traces in the ledger yet. Run cases via Tab 1 first.")
        return

    hitl_cases = [t for t in traces if t["final_decision"] == "HITL_ESCALATE"]
    auto_cases = [t for t in traces if t["final_decision"] == "AUTO_LOG"]

    st.write(f"**{len(hitl_cases)}** cases pending HITL review, "
             f"**{len(auto_cases)}** auto-cleared.")

    if hitl_cases:
        selected = st.selectbox("Select case for review",
                                [t["case_id"] for t in hitl_cases])
        if selected:
            trace = next(t for t in traces if t["case_id"] == selected)
            m = trace["stages"]["maker"]
            g = trace["stages"]["guardrail"]
            j = trace["stages"]["judge"]

            col1, col2 = st.columns(2)
            with col1:
                st.subheader("Maker Output")
                st.write(f"**Action:** {m['recommended_action']}")
                st.write(f"**Confidence:** {m['confidence']:.2%}")
                st.write(f"**Summary:** {m['risk_summary']}")
            with col2:
                st.subheader("Judge Flags")
                st.write(f"**Faithfulness:** {j['faithfulness_score']:.2%}")
                st.write(f"**Route:** {j['routing_decision']}")
                if j["policy_contradictions"]:
                    for pc in j["policy_contradictions"]:
                        st.error(pc)

            st.subheader("Human Override")
            override = st.radio(
                "Override decision:",
                ["Confirm HITL_ESCALATE", "Override to AUTO_LOG", "Escalate to BLOCK"],
                index=0,
            )
            if st.button("Submit Override"):
                trace["human_override"] = override
                st.success(f"Override logged: {override}")
                # Persist back to ledger
                persist_override(trace)


def persist_override(trace: dict):
    """Chain a human-override record into the canonical ledger.

    Same hash formula as the audit engine: record_hash =
    sha256(prev_hash || payload_json), so the override becomes part of
    the one tamper-evident trail that verify_ledger_integrity.py audits."""
    import hashlib
    import sqlite3
    conn = sqlite3.connect(LEDGER_PATH)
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
    prev = last[0] if last else "0" * 64
    payload_json = json.dumps(trace, sort_keys=True)
    rh = hashlib.sha256((prev + payload_json).encode()).hexdigest()
    conn.execute(
        "INSERT INTO ledger (event_type, control_id, payload_json, prev_hash,"
        " record_hash, created_at) VALUES (?,?,?,?,?,?)",
        ("human_override", None, payload_json, prev, rh,
         trace["stages"]["maker"]["timestamp"]),
    )
    conn.commit()
    conn.close()


# ---------------------------------------------------------------------------
# Tab 3: Audit Ledger & Red-Team Metrics
# ---------------------------------------------------------------------------

def tab3_audit_ledger():
    st.header("Audit Ledger & Red-Team Metrics")

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Hash-Chained Ledger")
        df = get_audit_ledger_rows()
        if not df.empty:
            st.dataframe(df, use_container_width=True)
            st.caption(f"{len(df)} rows in ledger")
        else:
            st.info("Ledger is empty. Run the audit pipeline first.")

    with col2:
        st.subheader("Red-Team Results")
        rt_df = get_redteam_results()
        if not rt_df.empty:
            st.dataframe(rt_df, use_container_width=True)
            passed = (rt_df["passed"] == True).sum() if "passed" in rt_df.columns else 0
            total = len(rt_df)
            st.metric("Pass Rate", f"{passed}/{total} ({passed/max(1,total)*100:.0f}%)")
        else:
            st.info("No red-team results yet. Run `python src/run_redteam_suite.py`.")

    # Tamper-evident verification
    st.subheader("Ledger Integrity Verification")
    if st.button("Verify Chain"):
        try:
            from verify_ledger_integrity import verify_chain
            ok, bad = verify_chain(LEDGER_PATH)
            if ok:
                st.success("VERIFIED — all rows intact")
            else:
                st.error(f"BROKEN at row {bad}")
        except Exception as e:
            st.error(f"Verification error: {e}")


# ---------------------------------------------------------------------------
# Main app
# ---------------------------------------------------------------------------

def main():
    st.set_page_config(page_title="BFSI AI Risk Governance Kit", layout="wide")
    st.title("BFSI AI Risk & Governance Kit — Investigation Co-Pilot Console")
    st.caption("Author: Vedant Konde | seed=42 | Deterministic offline mode")

    tab1, tab2, tab3 = st.tabs([
        "🔍 Live Co-Pilot",
        "👤 HITL Review Queue",
        "📊 Audit Ledger & Red-Team",
    ])

    with tab1:
        tab1_live_copilot()
    with tab2:
        tab2_hitl_queue()
    with tab3:
        tab3_audit_ledger()


if __name__ == "__main__":
    main()
