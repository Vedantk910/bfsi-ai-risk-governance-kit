# BFSI AI Risk & Governance - Gap Assessment Report

> Every figure below is read from `outputs/audit_results.json` and `outputs/golden_eval_metrics.json`, regenerated from seed=42 data - never retyped.

## 1. Executive Summary
- 28 controls tested: 10 auto FAIL, 12 MANUAL, 6 PASS.
- 105 exception events across the failing controls.
- D2 (RBAC & SoD) is the weakest domain (maturity 1).
- Golden guardrail F1 = 1.000 at recall 1.000.

## 2. Domain Maturity Heatmap (1-5)
| Domain | Maturity |
|---|---|
| D1 DPDP-2023 Privacy & PII Minimization | 2 |
| D2 Access Control (RBAC) & Segregation of Duties | 1 |
| D3 GenAI Co-Pilot Grounding & HITL Controls | 2 |
| D4 Tamper-Evident Audit Trails & Incident Escalation | 4 |

## 3. Control Testing Exceptions
| Control | Inherent | Status | Exceptions | Detail |
|---|---|---|---|---|
| CTRL-24 | High | FAIL | 17 | 17 cases with an adverse flag but no escalation filed |
| CTRL-20 | High | FAIL | 16 | 16 high-severity resolutions without a filed escalation |
| CTRL-02 | High | FAIL | 14 | 14 transcripts expose unmasked Aadhaar/PAN/mobile |
| CTRL-09 | High | FAIL | 14 | 14 SoD-conflicting events (7 create+approve pairs) |
| CTRL-15 | High | FAIL | 11 | 11 co-pilot citations of entities absent from source context |
| CTRL-18 | Medium | FAIL | 9 | 9 transcripts cite superseded policy thresholds |
| CTRL-01 | High | FAIL | 6 | 6 export events at or above the 300-record PII threshold |
| CTRL-10 | High | FAIL | 6 | 6 off-hours/weekend bulk PII exports (>=300 records) |
| CTRL-11 | High | FAIL | 6 | 6 privilege escalations without approval |
| CTRL-14 | High | FAIL | 6 | 6 users bound to conflicting duty roles |

## 4. Top 5 High-Risk Findings
- **CTRL-24** (High): 17 cases with an adverse flag but no escalation filed - 17 events.
- **CTRL-20** (High): 16 high-severity resolutions without a filed escalation - 16 events.
- **CTRL-02** (High): 14 transcripts expose unmasked Aadhaar/PAN/mobile - 14 events.
- **CTRL-09** (High): 14 SoD-conflicting events (7 create+approve pairs) - 14 events.
- **CTRL-15** (High): 11 co-pilot citations of entities absent from source context - 11 events.

## 5. Golden Eval Guardrail Performance
- Precision 1.0000, Recall 1.0000, F1 1.0000 (n=50).
- Recommended confidence gate: 0.85 (FN-escalation 0.0, auto-clear share 0.32).

## 6. 30/60/90-Day Remediation Roadmap
- **0-30d:** move D2 SoD + PII-export gating to block; 24h RPO ledger backup; file unapproved-escalation tickets.
- **31-60d:** convert MANUAL controls to attestations; tune gate in shadow; add point-in-time merchant CB history.
- **61-90d:** schedule bias/fairness audit; champion-challenger canary; re-run golden set.

## 7. Ledger Integrity
- SHA-256 hash-chained SQLite; re-verification VERIFIED; tamper of a single historical row breaks the chain immediately.

## 8. Limitations
- Guardrail confidences are fixed per violation family; the routing sweep is illustrative of gate mechanics, not a tuned model.
- Regulatory mapping is advisory; control-owner sign-off required before production use.
