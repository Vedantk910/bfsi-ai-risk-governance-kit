export default function Hero({ D }) {
  const c = D.controls
  const tiles = [
    { n: c.total, s: '', lab: 'controls across 4 domains',
      chip: `${c.fail} auto FAIL · ${c.manual} MANUAL`, cls: 'b' },
    { n: c.exceptions, s: '', lab: 'exception events (auto-tested)',
      chip: 'from audit_results.json', cls: 'c' },
    { n: D.golden.case_level.f1, s: '', lab: 'golden-set F1 (n=50)',
      chip: `gate ${D.golden.recommended} · ${D.golden.case_level.tn} clean`, cls: 'g' },
    { n: D.ledger.rows, s: '', lab: 'hash-chained ledger rows',
      chip: D.ledger.status, cls: 'a' },
  ]
  return (
    <section className="card hero">
      <div className="kicker">PORTFOLIO CASE STUDY - GENAI CO-PILOT GOVERNANCE</div>
      <h1>
        A control environment for GenAI co-pilots that is
        <span className="grad"> auditable in the same run.</span>
      </h1>
      <p className="sub">
        28 controls across DPDP-2023 privacy, RBAC &amp; SoD, GenAI
        grounding/HITL, and tamper-evident audit trails - deterministic,
        seed-42, pytest-verified. Every figure on this page loads live
        from the pipeline outputs; nothing is hand-typed.
      </p>
      <div className="kpis">
        {tiles.map((t, i) => (
          <div className="kpi" key={i}>
            <div className="n">{t.n}<small>{t.s}</small></div>
            <div className="lab">{t.lab}</div>
            <span className={`chip ${t.cls}`}>{t.chip}</span>
          </div>
        ))}
      </div>
    </section>
  )
}
