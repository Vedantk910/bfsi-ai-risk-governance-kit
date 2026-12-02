export default function ExceptionsHBar({ D }) {
  const rows = D.fails
  const mx = Math.max(...rows.map(r => r.exceptions)) || 1
  const total = rows.reduce((a, r) => a + r.exceptions, 0)
  return (
    <article className="card c7">
      <div className="ch">
        <h3>Exception Volume by Failing Control</h3>
        <span className="aux">{rows.length} controls · {total} events</span>
      </div>
      <div className="hbars">
        {rows.map(r => {
          const hot = r.exceptions >= 12
          return (
            <div className="hbar" key={r.id}>
              <div className="id num">
                {r.id}
                <span>{r.domain} · {r.inherent.toLowerCase()} inherent</span>
              </div>
              <div className="hbar-mid">
                <div className={`track ${hot ? 'hot' : 'warm'}`}
                  role="img"
                  aria-label={`${r.id}: ${r.exceptions} exception events`}>
                  <i style={{ width: `${(r.exceptions / mx * 100).toFixed(1)}%` }}></i>
                </div>
                <small>{r.detail}</small>
              </div>
              <div className="val num">{r.exceptions}</div>
            </div>
          )
        })}
      </div>
    </article>
  )
}
