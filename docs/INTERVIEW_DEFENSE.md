# Interview Defense - BFSI AI Risk & Governance Kit

Companion to the README. Every number cited here is a pipeline output from
this session's verified runs (seed=42).

## (a) Three-minute structured executive walkthrough

**[0:00-0:25] The problem.** "This is a control environment for a GenAI
co-pilot that assists BFSI fraud and KYC investigators. The risk is two-sided:
the co-pilot leaks PII - an unmasked Aadhaar in a transcript is a DPDP-2023
processor failure - and it mis-routes: a high-severity case it auto-clears
becomes a full chargeback plus regulatory exposure. A rules-only co-pilot
isn't enough, because the failure mode is a *hallucination and a wrong
escalation*, which you cannot catch with one threshold."

**[0:25-1:15] The design.** "Four control domains, 28 controls total. D1 is
DPDP-2023 privacy and PII minimization - export thresholds, unmasked-PII
scans. D2 is access control: SoD, off-hours bulk export, privilege
escalation. D3 is the GenAI-specific layer - grounding, policy staleness,
high-severity human gates. D4 is the audit-trail integrity itself: a
SHA-256 hash-chained ledger that re-verifies after every run. Each control
is deterministic and runs in the same pipeline as the model it governs, so
the control environment is testable, not just documented."

**[1:15-2:20] The evidence.** "On the seed-42 dataset - 60 transcripts,
200 access events, 50 golden cases - ten automated controls fail with
105 exception events; the weakest domain is D2 at maturity 1, driven by
SoD pairs and off-hours bulk PII export. The deterministic guardrail
detector hits F1 1.0 on the golden set with a recommended confidence gate
of 0.85: below that, auto-clear; above it, route by severity. The ledger
re-verifies intact, and a single-row tamper demo breaks it immediately -
the audit trail is itself a control, and I can prove it."

**[2:20-3:00] The so-what.** "The deliverable is not 'we built a model' -
it's a control environment a Big 4 team can attest to: an RCM with a live
dashboard, a gap report, and a remediation roadmap. The honest caveats are
on the roadmap slide: the confidences are fixed constants, not learned; the
golden set is our own; twelve controls are MANUAL by design. Those are the
three things I would close first in production."

## (b) Ten tough follow-up Q&As

**1. F1 = 1.0 on the golden set - why should I believe that number?**
Because the denominator is visible: 42 labeled violations, 8 clean cases,
zero false positives, zero false negatives (from
`outputs/golden_eval_metrics.json`: tp=42 fp=0 fn=0 tn=8). The honest
answer is that it is a detector evaluated on *its own benchmark's label
set* - I would not quote 1.0 to a hiring manager as production
generalization. It means the deterministic gate catches every violation
family we seeded and never over-escalates a clean case.

**2. The confidences are hardcoded (0.88-0.98). Isn't that fabricating
uncertainty?**
It's a *design choice*, documented as such in the README limitations. The
constant-per-family confidences make the gate analysis reproducible and let
the sweep show the operating tradeoff; in production the constants are
replaced by a calibrated confidence head. What I will not do is pretend a
fixed constant is a learned probability.

**3. How does the ledger actually stop someone from editing a past audit
row?**
It's a hash chain: every row stores `prev_hash` and
`record_hash = sha256(prev_hash || payload)`. Edit any historical payload
and every subsequent `record_hash` stops matching - `verify_chain()` walks
forward from the genesis hash and reports the first bad row (the tamper
demo breaks exactly at row 2 of the scratch copy). It is *tamper-evident*,
not tamper-proof - the honest term - which is what an audit trail
delivers; immutability comes from who holds the verified chain.

**4. CTRL-22 (the ledger self-check) - how does a control test itself
without circularity?**
It doesn't fully: CTRL-22 re-verifies the chain *up to the write that
closed it*, and the integrity of the chain as a whole still depends on the
verification process itself being trustworthy - which is why the
verification is a separate script (`verify_ledger_integrity.py`) that the
owner can run independently. The circularity is bounded and disclosed; the
roadmap adds a third-party re-verification step.

**5. SoD - why is a 15-minute create+approve window the right one, and why
not just check roles?**
Both, deliberately. The window join catches the *transactional* SoD
violation (the user did both acts on the same day); the role check
(CTRL-14) catches the *structural* one (u09 holds
`fraud_analyst|model_trainer`). A user can hold clean roles and still
break SoD on a given day - exercise 01's fixed query returns 6 pairs while
the u09 pair is correctly excluded from it, because it's caught at the
role layer instead. The 15-minute figure is a judgment, and I can say so -
the kit's answer is to make the window a config knob, not a magic constant.

**6. Why out-of-time separation on a synthetic dataset? Doesn't it not
leak anyway?**
Two reasons. First, the discipline is the point: any dataset - real or
synthetic - should be audited against a split that would hold in
production (Jan-Jun co-pilot vs Jul access events), because the day the
data becomes real, that is the split you have to keep. Second, it's what
a reviewer asks - "show me where your test set comes from" - and the
answer is clean: disjoint PII, disjoint case ids, strictly later window.
The tests `test_zero_data_leakage_golden_vs_logs` and
`test_out_of_time_separation` enforce it, not a comment.

**7. Twelve controls are MANUAL. What are they actually, and why can't
you automate them?**
Owner attestation, quarterly reviews, DSAR/SLA walkthroughs - CTRL-03,
04, 05, 06, 08, 12, 13, 16, 17, 25, 26, 28. The control is *the
attestation or the review*, not a data property: "was consent captured
before this engagement" is a document question, not a regex. Reporting
them as MANUAL is the honest state - scoring them PASS would be exactly
the fabricated-metric behavior the audit should prevent.

**8. What's the P&L of a mis-route, concretely?**
A high-severity fraud case auto-cleared at 1.8% of volume: the full
chargeback (no recovery), dispute-ops cost per case, plus the DPDP s.8
exposure if PII was involved. The gate at 0.85 trades 32% auto-clear for
zero FN escalation on the golden set - the P&L question is whether 32%
analyst-free closure is worth the tail risk; the kit's answer is to make
that tradeoff explicit in the sweep, not hidden in a threshold someone
picks.

**9. Why a hash chain instead of just signing each row?**
Signing each row (HMAC with a key) protects against content edits, not
against *insertion, deletion, reordering* between rows. A chain makes
the sequence itself the integrity object: delete row 7 and the whole
suffix stops verifying; insert a forged row and the next row's
`prev_hash` no longer matches. It's the same reason blockchains use
chains - it's the cheap, no-key infrastructure version of
tamper-evidence, and the test suite verifies both properties.

**10. If I hand this to a real bank, what breaks first?**
The confidences (they become a learned head - item 2), the static CSV
RBAC feed (it becomes a Kafka stream), and the SoD window (it becomes a
role-graph with time-boxed duty analysis). What does *not* break is the
control framework itself: the 28 controls, the domain mapping, the ledger
integrity model - those are the durable parts, and that's the part worth
selling.

## (c) Broken exercises

Three deliberately-broken files are in `exercises/` for a manual
diagnosis exercise; each has one subtle bug and a verified fix:

| File | Intended behavior | The subtle bug |
|---|---|---|
| `01_broken_sod_detection.sql` | SoD create+approve pairs within 15 min | window unit: `15 * 60 * 24` (day, not minutes) - catches 0 instead of 6 pairs |
| `02_broken_pii_export.sql` | off-hours/weekend bulk PII exports | `hour()` does not exist in SQLite; plus `> 18` vs `>= 18` boundary |
| `03_broken_residual_risk.py` | residual-risk rollup matching the RCM formula | High-inherent + MANUAL collapses to Low instead of Medium (Medium bucket: 1 instead of 6) |

`exercises/ANSWER_KEY.md` has the verified outputs for each (0 vs 6
pairs, 5 vs 6 events, Medium=1 vs 6) - the numbers were confirmed by
running the fixed versions against the real seed-42 data.
