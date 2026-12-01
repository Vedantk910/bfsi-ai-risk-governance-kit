export default function ExceptionsHBar({ D }) {
  const rows = D.fails
  const mx = Math.max(...rows.map(r => r.exceptions)) || 1
  return (
    <article className="card s7">
      <header>
        <span className="ttl">Exception volume by failing control</span>
        <span className="chip b">{rows.length} controls · {rows.reduce((a, r) => a + r.exceptions, 0)} events</span>
      </header>
      {rows.map((r, i) => (
        <div className="hrow" key={i}>
          <div className="hl">
            <span>{r.id} · {r.domain} · {r.inherent}-inherent</span>
            <b>{r.exceptions}</b>
          </div>
          <div className="htrack" style={{ paddingRight: 30 }}>
            <i className={r.exceptions >= 12 ? '' : 'mut'}
               style={{ width: `${(r.exceptions / mx * 100).toFixed(1)}%` }} />
            <em>{r.detail.length > 44 ? r.detail.slice(0, 42) + '…' : r.detail}</em>
          </div>
        </div>
      ))}
    </article>
  )
}
