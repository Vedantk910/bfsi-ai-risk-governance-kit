function CheckIcon() {
  return (
    <svg viewBox="0 0 16 16" aria-hidden="true">
      <circle cx="8" cy="8" r="7" fill="none" stroke="currentColor" strokeWidth="1.4" />
      <path d="M4.8 8.2 7 10.4l4.2-4.8" fill="none" stroke="currentColor"
        strokeWidth="1.4" strokeLinecap="round" strokeLinejoin="round" />
    </svg>
  )
}

/**
 * The signature artifact of this project: the SHA-256 hash chain,
 * rendered as linked hash cells with a verification seal.
 * Every value shown is read from the pipeline feed (D.ledger).
 */
export default function LedgerChain({ ledger, delay = 0 }) {
  const n = ledger.rows
  return (
    <section
      className="chain reveal"
      style={{ transitionDelay: `${delay}ms` }}
      aria-label="SHA-256 hash-chained audit ledger"
    >
      <div className="head">
        <span className="t">SHA-256 hash chain · one tamper-evident trail</span>
        <span className="seal"><CheckIcon /><span>{ledger.status} · {n} rows</span></span>
      </div>
      <div className="hnodes">
        <div className="hnode gen">
          <div className="cell" title="Row 0000 — genesis record, prev_hash zeroed">
            0000 · {ledger.genesis}
          </div>
        </div>
        <div className="hlink" aria-hidden="true"></div>
        <div className="hnode mid">
          <div className="cell"
            title="Audit-engine control results and co-pilot traces, chained in order">
            + {n - 2} chained rows · prev<sub>hash</sub> → record<sub>hash</sub>
          </div>
        </div>
        <div className="hlink" aria-hidden="true"></div>
        <div className="hnode last">
          <div className="cell" title="Tail record — re-verification passes">
            row {String(n).padStart(4, '0')} · sealed
          </div>
        </div>
      </div>
      <div className="foot">
        <div className="m"><span className="k">rows</span><span className="v">{n}</span></div>
        <div className="m"><span className="k">genesis</span><span className="v">{ledger.genesis}</span></div>
        <div className="m"><span className="k">re-verification</span><span className="v good">{ledger.status}</span></div>
        <div className="m"><span className="k">tamper demo</span><span className="v bad">{ledger.tamper_demo}</span></div>
      </div>
    </section>
  )
}
