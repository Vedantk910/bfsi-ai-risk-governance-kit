export default function KriChart({ D }) {
  const pts = D.kri.daily
  const W = 560, H = 232, L = 34, R = 14, T = 14, B = 22
  const gs = pts.map(p => p.g), ms = pts.map(p => p.m)
  const hi = Math.max(...gs), iHi = gs.indexOf(hi)
  const yHi = hi * 1.12
  const X = i => L + (W - L - R) * i / (pts.length - 1)
  const Y = v => T + (H - T - B) * (1 - v / yHi)
  const line = a => a.map((v, i) => `${i ? 'L' : 'M'}${X(i).toFixed(1)},${Y(v).toFixed(1)}`).join(' ')
  const ticks = [0, 5, 10, 15].filter(t => t <= yHi)
  const avg = Math.round(gs.reduce((a, b) => a + b, 0) / gs.length)
  const xLab = (i, label) => (
    <text key={i} className="axis" x={X(i)} y={H - 4}
      textAnchor={i === 0 ? 'start' : i === pts.length - 1 ? 'end' : 'middle'}>{label}</text>
  )
  return (
    <article className="card c7">
      <div className="ch">
        <h3>Control-Exception KRI · 30-Day Run Rate</h3>
        <span className="aux">avg {avg} · peak {hi}</span>
      </div>
      <svg className="chart" viewBox={`0 0 ${W} ${H}`}
        role="img"
        aria-label={`daily exception run-rate over 30 days, peak ${hi} on day ${iHi + 1}, 7-day moving average alongside`}>
        {ticks.map(t => (
          <g key={t}>
            <line className="gridline" x1={L} x2={W - R} y1={Y(t)} y2={Y(t)} />
            <text className="axis" x={L - 8} y={Y(t) + 3} textAnchor="end">{t}</text>
          </g>
        ))}
        <path className="l-m" d={line(ms)} />
        <path className="l-g" d={line(gs)} />
        <circle className="dot-pk" cx={X(iHi)} cy={Y(hi)} r="3.5" />
        <text className="axis pk" x={X(iHi)} y={Y(hi) - 9} textAnchor="middle">{hi}</text>
        {xLab(0, 'day 1')}
        {xLab(9, '10')}
        {xLab(19, '20')}
        {xLab(pts.length - 1, 'day 30')}
      </svg>
      <div className="legend">
        <span><i style={{ background: 'var(--rust)' }}></i>exception run-rate (derived)</span>
        <span><i className="dash"></i>7-day moving average</span>
      </div>
    </article>
  )
}
