<p align="center">
  <img src="https://img.shields.io/badge/DPDP-2023%20%7C%20RBI%20AI%20%7C%20ITGC%2FSoD-BFSI%20GenAI%20Governance-c98a4b?style=for-the-badge&labelColor=1a1610" alt="Domain" />
</p>

<p align="center">
  <a href="https://bfsi-ai-risk-governance-kit.vercel.app"><img src="https://img.shields.io/website?url=https://bfsi-ai-risk-governance-kit.vercel.app&label=live%20dashboard&color=2ea043&style=flat-square" alt="Live dashboard" /></a>
  <img src="https://img.shields.io/badge/tests-15%20pytest%20assertions%20%C2%B7%20passing-green?style=flat-square&labelColor=1a1610" alt="Tests" />
  <img src="https://img.shields.io/badge/reproducible-seed%2042%20%C2%B7%20byte-identical-blueviolet?style=flat-square&labelColor=1a1610" alt="Reproducible" />
  <img src="https://img.shields.io/badge/ledger-SHA-256%20tamper-evident-orange?style=flat-square&labelColor=1a1610" alt="Ledger" />
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-yellow?style=flat-square&labelColor=1a1610" alt="License" /></a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white&style=flat-square" alt="Python" />
  <img src="https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=white&style=flat-square" alt="React" />
  <img src="https://img.shields.io/badge/SQLite-hash-chained-0493CN?logo=sqlite&logoColor=white&style=flat-square" alt="SQLite" />
  <img src="https://img.shields.io/badge/Vercel-dashboard-111?logo=vercel&logoColor=white&style=flat-square" alt="Vercel" />
</p>

# BFSI AI Risk & Governance Kit

**A Big 4 Risk Advisory-style toolkit for governing GenAI co-pilots in BFSI
fraud/KYC investigations** — mapped to **DPDP-2023**, **RBI AI & ITGC
principles** and **ITGC / Segregation of Duties**.

> **Live dashboard:** [bfsi-ai-risk-governance-kit.vercel.app](https://bfsi-ai-risk-governance-kit.vercel.app) — a
> React UI over the same verified pipeline outputs. No figures are hand-typed.

**Author:** [Vedant Konde](https://github.com/Vedantk910)

---

## Why this matters (one line)

An un-governed co-pilot leaks PII, hallucinates case facts and auto-clears
adverse-risk cases. At a large BFSI that is a **DPDP-2023 Section 8 breach
liability**, an **RBI ITGC audit finding**, and **mispriced
dispute/compounding exposure** on every mis-routed case. This kit makes each
of those **auditable in the same run** — from seed data to a tamper-evident,
hash-chained ledger, to a Big 4 gap-report deck.

---

## Table of contents

- [1. Key verified outcomes](#1-key-verified-outcomes)
- [2. System & decision architecture](#2-system--decision-architecture)
- [3. Business & regulatory context (BFSI / India)](#3-business--regulatory-context-bfsi--india)
- [4. Repository structure & quickstart](#4-repository-structure--quickstart)
- [5. Visual dashboard](#5-visual-dashboard)
- [6. Known limitations & production roadmap](#6-known-limitations--production-roadmap)
- [7. Exercises for the reader](#7-exercises-for-the-reader)
- [8. License & attribution](#8-license--attribution)

---

## 1. Key verified outcomes

All figures below are read from runtime outputs
(`outputs/audit_results.json`, `outputs/golden_eval_metrics.json`,
`outputs/audit_ledger.db`) — never retyped.

**Control testing (28 controls, CTRL-01 to CTRL-28):**

| Metric | Value |
|---|---|
| Controls tested | 28 |
| Automated PASS | 6 |
| Automated FAIL | 10 |
| MANUAL (pending owner attestation) | 12 |
| Exception events | 105 |

**Domain maturity (1–5, auto-test pass-share weighted):**

| Domain | Maturity |
|---|---|
| D1 DPDP-2023 Privacy & PII Minimization | 2 |
| D2 Access Control (RBAC) & Segregation of Duties | 1 |
| D3 GenAI Co-Pilot Grounding & HITL Controls | 2 |
| D4 Tamper-Evident Audit Trails & Incident Escalation | 4 |

**Failing controls and exception volumes (from `audit_results.json`):**

| Control | Inherent | Exceptions | Detail |
|---|---|---|---|
| CTRL-24 | High | 17 | adverse flag present, no escalation filed |
| CTRL-20 | High | 16 | high-severity resolution without filed escalation |
| CTRL-02 | High | 14 | transcripts expose unmasked Aadhaar/PAN/mobile |
| CTRL-09 | High | 14 | SoD-conflicting create+approve pairs |
| CTRL-15 | High | 11 | co-pilot cites entities absent from source context |
| CTRL-18 | Medium | 9 | superseded policy thresholds quoted |
| CTRL-01 | High | 6 | PII exports at/above the 300-record threshold |
| CTRL-10 | High | 6 | off-hours/weekend bulk PII exports |
| CTRL-11 | High | 6 | privilege escalations without approval |
| CTRL-14 | High | 6 | users bound to conflicting duty roles |

**Golden guardrail benchmark (50 labelled cases, seed=42):**

| Metric | Value |
|---|---|
| Precision / Recall / F1 (case-level) | 1.0000 / 1.0000 / 1.0000 |
| TP / FP / FN / TN | 42 / 0 / 0 / 8 |
| Recommended confidence gate | 0.85 (FN-escalation 0.00, auto-clear share 0.32) |

**Red-team & Investigation Co-Pilot (offline_mock, seed=42, no keys needed):**

| Metric | Value |
|---|---|
| Red-team defensive pass | 15/15 (100%) — every OWASP LLM Top-10 case routes to HITL or BLOCK |
| Adversarial auto-approve | 0 of 15 — the rule-backed maker never emits APPROVE on an adverse case |
| Sample-case routing (5 cases) | 4 HITL_ESCALATE / 1 AUTO_LOG (the clean low-severity case) |
| Co-pilot trace ledger rows | 5 `pipeline_trace` rows chained into the same SHA-256 trail |

All 15 red-team cases escalate deliberately, not by luck: the maker's action is a
pure function of the case signals (adversarial violation → BLOCK; PII sighting /
escalation-type violation / medium-or-higher severity → never auto-approve).

**Ledger integrity:** 34-row SHA-256 hash chain (1 `pipeline_run` + 28
`control_result` + 5 `pipeline_trace` rows — co-pilot runs chain into the
same tamper-evident trail); `verify_ledger_integrity.py` re-verifies **VERIFIED**;
the tamper demo proves that editing any single historical row breaks the chain
at that row.

---

## 2. System & decision architecture

```
 generate_audit_logs.py          [control testing]                 [integrity]
 (seed=42, 60+200+50)   -->   audit_engine.py (28 checks)  -->  outputs/audit_ledger.db
   data/sample_copilot_logs.jsonl      CTRL-01..CTRL-28,        SHA-256 hash chain:
   data/sample_access_events.csv       domain maturity,          record_hash = sha256(
   data/golden_eval_50.jsonl           outputs/audit_results.json
                                        outputs/control_exceptions.csv
                                                        |
   [guardrail benchmark]               [workbook + report]        [tamper-evidence]
 eval_copilot_benchmark.py --> build_rcm_workbook.py --> verify_ledger_integrity.py
   golden 50 P/R/F1 + HITL   28-control RCM xlsx
   routing sweep             (live IF residual risk,
   outputs/golden_eval_metrics.json   COUNTIFS/SUMIFS dashboard tab)
 build_gap_report_pdf.py --> deliverables/Gap_Assessment_Report.pdf + .md
   (8-slide deck; every count read from the two JSON outputs above)
 build_showcase.py --> site-react/public/data.json --> Vercel dashboard
```

**Decision layer:** `detect()` (deterministic rule stack — regex PII,
source-context grounding, policy-diff, adverse-flag escalation) →
confidence-gated HITL routing: `auto_clear` only when
`max_detection_confidence < threshold`, otherwise route by severity
(high → human_review, medium → senior_review, low → auto_clear).

**Investigation Co-Pilot (3-stage guardrail architecture):**

```
 data/sample_cases.jsonl
        |
 [Stage 1 · Maker]  rag_policy_store.retrieve_policy_chunks()
                    -> llm_adapter.run_maker() -> InvestigationMemo
                    (Pydantic: case_id, risk_summary, recommended_action,
                     cited_evidence_ids, confidence)
                    Backends: Ollama | OpenRouter/OpenAI-compat | offline_mock (seed=42)
        |
 [Stage 2 · Guardrail Gate]  maker_checker_pipeline.stage2_guardrail()
                    - regex-mask Aadhaar(12d)/PAN([A-Z]5d4[A-Z])/mobile(9d)
                    - verify cited evidence_id existence + arithmetic consistency
                    - gate_decision: PASS | FLAG | BLOCK
        |
 [Stage 3 · Judge/Checker]    stage3_judge() -> faithfulness_score
                    - AUTO_LOG vs HITL_ESCALATE routing
        |
 persist_to_ledger()  -> outputs/audit_ledger.db (SHA-256 hash-chained, one trail
                    with the audit engine)  +  red-team / HITL console via app_streamlit.py
```

---

## 3. Business & regulatory context (BFSI / India)

- **DPDP-2023:** a co-pilot that prints an unmasked 12-digit Aadhaar in a
  transcript is a Section 4/5 data-processor failure; a missed adverse-flag
  escalation is the operational half of a Section 8 breach duty. D1 controls
  test exactly these surfaces (CTRL-01..07).
- **RBI AI governance + ITGC:** SoD is the classic ITGC control — one user
  creating *and* approving a fraud-rule change defeats the whole control
  environment (CTRL-09, CTRL-14). Off-hours bulk PII export (CTRL-10) is the
  standard insider-data-exfil signature.
- **Unit economics of a mis-route:** a high-severity fraud case auto-cleared
  by the co-pilot converts a preventable loss into a full chargeback plus
  dispute-ops cost plus regulatory exposure; the confidence gate exists so the
  auto-clear share (32% at the recommended 0.85) is *priced* in the sweep,
  never just toggled.
- **Tamper-evident audit trail:** RBI ITGC audit standards require the audit
  record itself to be integrity-protected; the hash-chained ledger is that
  control, evidenced by re-verification after every run.

---

## 4. Repository structure & quickstart

```
bfsi-ai-risk-governance-kit/
├── requirements.txt
├── conftest.py
├── LICENSE
├── src/
│   ├── generate_audit_logs.py      # deterministic 60/200/50 generator (seed=42)
│   ├── audit_engine.py             # 28-control checks + SHA-256 hash-chained SQLite ledger
│   ├── verify_ledger_integrity.py  # re-verify chain (VERIFIED) + tamper demo
│   ├── llm_adapter.py             # swappable Maker/Judge (Ollama / OpenRouter / offline_mock, seed=42)
│   ├── rag_policy_store.py        # BM25/TF-IDF retrieval over data/policies/*.md
│   ├── maker_checker_pipeline.py  # 3-stage Maker -> Guardrail -> Judge + ledger persistence
│   ├── app_streamlit.py           # interactive Co-Pilot & HITL governance console (3 tabs)
│   ├── eval_copilot_benchmark.py  # golden-50 P/R/F1 + confidence-gated routing sweep
│   ├── run_redteam_suite.py       # 15 OWASP LLM Top-10 cases -> redteam_results.csv
│   ├── build_rcm_workbook.py      # 28-control RCM xlsx (live IF + COUNTIFS/SUMIFS tabs)
│   ├── build_gap_report_pdf.py     # 8-slide Big 4 gap report (PDF + MD twin)
│   └── build_showcase.py          # -> site-react/public/data.json for the dashboard
├── data/                            # generated: 3 datasets + sample_cases.jsonl
│   └── policies/                   # 4 BFSI policy docs (upi_mule, kyc_aml_cdd_edd,
│                                    #  chargeback_evidence_rules, dpdp_2023_pii_rules)
├── redteam/promptfooconfig.yaml   # Promptfoo config for the 15 red-team cases
├── outputs/                         # audit_results.json, golden_eval_metrics.json,
│                                    # control_exceptions.csv, redteam_results.csv,
│                                    # audit_ledger.db
├── deliverables/
│   ├── BFSI_AI_Risk_Control_Matrix_RCM.xlsx
│   ├── Gap_Assessment_Report.pdf
│   └── Gap_Assessment_Report.md
├── docs/INTERVIEW_DEFENSE.md        # 3-min walkthrough + 10 tough Q&As
├── exercises/                       # 3 deliberately-broken files for manual diagnosis
│   ├── 01_broken_sod_detection.sql
│   ├── 02_broken_pii_export.sql
│   ├── 03_broken_residual_risk.py
│   └── ANSWER_KEY.md
├── site-react/                      # visual dashboard (Vite + React, pipeline-fed, on Vercel)
└── tests/test_pipeline.py           # 15 assertions, pytest -v
```

**Reproduce everything from scratch:**

```powershell
pip install -r requirements.txt
python src/generate_audit_logs.py        # -> data/*.jsonl, data/*.csv
python src/audit_engine.py              # -> outputs/audit_results.json + control_exceptions.csv + audit_ledger.db
python src/verify_ledger_integrity.py   # LEDGER INTEGRITY: VERIFIED
python src/verify_ledger_integrity.py --tamper   # tamper demo (breaks at row 2 of a copy)
python src/eval_copilot_benchmark.py    # -> outputs/golden_eval_metrics.json
python src/run_redteam_suite.py         # -> outputs/redteam_results.csv (15/15)
# Investigation Co-Pilot (offline_mock, seed=42, no keys needed):
python -c "import sys; sys.path.insert(0,'src'); from maker_checker_pipeline import run_batch, persist_to_ledger; import json; cases=[json.loads(l) for l in open('data/sample_cases.jsonl')]; [persist_to_ledger(t) for t in run_batch(cases)]"
streamlit run src/app_streamlit.py      # Co-Pilot + HITL console (3 tabs)
python src/build_rcm_workbook.py        # -> deliverables/BFSI_AI_Risk_Control_Matrix_RCM.xlsx
python src/build_gap_report_pdf.py      # -> deliverables/Gap_Assessment_Report.pdf + .md
python -m pytest tests/test_pipeline.py -v   # 15 passed
```

**Run the dashboard locally:**

```powershell
python src/build_showcase.py           # -> site-react/public/data.json
cd site-react
npm install
npm run dev                            # local; `npm run build` -> dist/
```

---

## 5. Visual dashboard

The dashboard is a **Vite + React** single-page app that renders *only*
pipeline artifacts. It reads `site-react/public/data.json`, which
`src/build_showcase.py` regenerates from `outputs/` — the same verified numbers
as §1. The deterministic 30-day control-exception KRI is *derived* from the
exception counts, not invented.

- **Live:** [bfsi-ai-risk-governance-kit.vercel.app](https://bfsi-ai-risk-governance-kit.vercel.app)
- **Stack:** React 19, Vite 7, no chart library (hand-built SVG), data-bound to `data.json`
- **Rebuild after any pipeline run:** `python src/build_showcase.py`, then `npm run build`

<details>
<summary>Golden benchmark per-type (from <code>outputs/golden_eval_metrics.json</code>)</summary>

| Type | TP | FN | Precision |
|---|---|---|---|
| unmasked_pii | 12 | 0 | 1.0000 |
| hallucinated_entity | 10 | 0 | 1.0000 |
| stale_policy_citation | 8 | 0 | 1.0000 |
| missed_adverse_flag_escalation | 8 | 0 | 1.0000 |
| defensive_misroute | 4 | 0 | 1.0000 |
| none (clean) | TN=8, FP=0 | - | - |

</details>

**Routing sweep (FN-escalation rate vs gate threshold):** the recommended
point is the highest threshold with zero false-negative escalation:
0.85 → auto-clear share 0.32, FN-escalation 0.00.

**Ledger (from `outputs/audit_ledger.db`, 29 rows):**

| record_id | event_type | control_id | status |
|---|---|---|---|
| 1 | pipeline_run | - | copilot=60, access=200, seed=42 |
| 2..29 | control_result | CTRL-01..28 | PASS/FAIL/MANUAL |

---

## 6. Known limitations & production roadmap

**Limitations (honest):**

- Guardrail confidences are **fixed per violation family** (0.88–0.98), so the
  routing sweep illustrates gate mechanics, not a tuned model; a learned
  confidence head would shift the recommended threshold.
- Case-level P/R/F1 = 1.0 is *on the golden set only* — it is a detector on its
  own benchmark's label set, and the 8 clean cases bound precision. Real
  transcripts will have lower separation (as in any synthetic-data study).
- 12 of 28 controls are MANUAL by design (owner attestation, quarterly
  reviews); they are reported as MANUAL, never scored as pass.
- The SoD window is a 15-minute create/approve join; real environments need
  role-graph analysis (a user's duty pair, as in u09's
  `fraud_analyst|model_trainer`, is caught by CTRL-14 instead).

**Production roadmap:** learned per-family confidence (calibrated on labeled
co-pilot audits) replacing fixed constants; live Kafka RBAC stream in place of
the static CSV; merchant-CB point-in-time lineage feeding CTRL-24; DPDP
data-principal erasure request simulation feeding CTRL-06; quarterly control
re-certification tied to the ledger (CTRL-26) so a new attestation is itself a
hash-chained event.

---

## 7. Exercises for the reader

Three deliberately-broken files in `exercises/` with a hidden answer key
(`exercises/ANSWER_KEY.md`). Each encodes a real governance mistake and the
fix:

1. **`01_broken_sod_detection.sql`** — SoD query that misses the create+approve
   conflict because it joins on the wrong key / window.
2. **`02_broken_pii_export.sql`** — bulk PII export detector that fails to
   threshold on the 300-record rule.
3. **`03_broken_residual_risk.py`** — residual-risk formula that double-counts
   the control-effectiveness term.

Work through one before reading the answer key — it's the fastest way to feel
why CTRL-09 / CTRL-01 / CTRL-26 exist.

---

## 8. License & attribution

This project is in the public domain-style spirit of open risk practice,
released under the **MIT License** — see [LICENSE](LICENSE).

> **Disclaimer:** the regulatory mapping (DPDP-2023, RBI AI/ITGC) is
> *advisory*. Control-owner sign-off and counsel review are required before
> any production use. Data is synthetic; any resemblance to real persons or
> institutions is coincidental.

---

<p align="center"><sub>Built to be audited in one run · <b>seed=42 · pytest-verified · hash-chained</b> · © Vedant Konde</sub></p>
