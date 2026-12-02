import LedgerChain from './LedgerChain.jsx'

export default function Hero({ D }) {
  const c = D.controls
  const f1 = D.golden.case_level.f1.toFixed(2)
  const cells = [
    { n: c.total, k: 'controls in scope',
      sub: `${c.pass} pass · ${c.manual} manual`, tag: { t: `${c.fail} failing`, cls: 'bad' } },
    { n: c.exceptions, k: 'exception events',
      sub: `across ${c.fail} failing controls` },
    { n: f1, k: 'golden-set F1',
      sub: `n=${D.golden.n} · gate ${D.golden.recommended}` },
    { n: D.ledger.rows, k: 'hash-chained rows',
      sub: 'audit engine + co-pilot traces', tag: { t: D.ledger.status, cls: 'ok' } },
  ]
  return (
    <div className="masthead">
      <div className="eyebrow reveal" style={{ transitionDelay: '0ms' }}>
        portfolio 01 · genai co-pilot governance · bfsi
      </div>
      <h1 className="reveal" style={{ transitionDelay: '70ms' }}>
        A control environment for GenAI co-pilots that audits itself in the same run
      </h1>
      <p className="sub reveal" style={{ transitionDelay: '150ms' }}>
        28 controls across DPDP-2023 privacy, access &amp; SoD, GenAI grounding
        and human-in-the-loop routing, and tamper-evident audit trails —
        deterministic at seed&nbsp;42, pytest-verified, hash-chained. Every
        figure on this page loads live from the pipeline outputs; nothing is
        hand-typed.
      </p>
      <LedgerChain ledger={D.ledger} delay={240} />
      <div className="rail reveal" style={{ transitionDelay: '320ms' }}>
        {cells.map((t, i) => (
          <div className="cell" key={i}>
            <div className="n num">{t.n}</div>
            <div className="k">{t.k}</div>
            <div className="s">{t.sub}</div>
            {t.tag && <span className={`tag ${t.cls}`}><i aria-hidden="true"></i>{t.tag.t}</span>}
          </div>
        ))}
      </div>
    </div>
  )
}
