const C = { acc: '#c8623d', co: '#b03a2a', mut: '#8a8073' }

export default function KriChart({ D }) {
  const pts = D.kri.daily
  const W = 560, H = 240, P = 16
  const gs = pts.map(p => p.g), ms = pts.map(p => p.m)
  const hi = Math.max(...gs), iHi = gs.indexOf(hi)
  const lo = Math.min(...ms) * 0.85 || 0
  const range = (hi - lo) || 1
  const X = i => P + (W - 2 * P) * i / (pts.length - 1)
  const Y = v => H - P - (H - 2 * P) * ((v - lo) / range)
  const line = a => a.map((v, i) => `${i ? 'L' : 'M'}${X(i).toFixed(1)},${Y(v).toFixed(1)}`).join(' ')
  const area = `${line(gs)}L${X(pts.length - 1).toFixed(1)},${H - P} L${X(0).toFixed(1)},${H - P} Z`
  const avg = Math.round(gs.reduce((a, b) => a + b, 0) / gs.length)

  return (
    <article className="card s8">
      <header>
        <span className="ttl">Control-exception KRI - run-rate (derived, 30-day)</span>
        <span className="chip c">avg {avg} · peak {hi}</span>
      </header>
      <svg className="big" viewBox={`0 0 ${W} ${H}`} role="img" aria-label="exception run-rate">
        <defs>
          <linearGradient id="ag" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor={C.acc} stopOpacity=".5" />
            <stop offset="1" stopColor={C.acc} stopOpacity="0" />
          </linearGradient>
        </defs>
        <path d={area} fill="url(#ag)" />
        <path d={line(ms)} stroke={C.mut} strokeWidth="1.6"
          strokeDasharray="4 4" fill="none" opacity=".9" />
        <path d={line(gs)} stroke={C.acc} strokeWidth="2.4" fill="none"
          style={{ filter: 'drop-shadow(0 2px 4px rgba(200,98,61,.35))' }} />
        <circle cx={X(iHi).toFixed(1)} cy={Y(hi).toFixed(1)} r="4" fill={C.co} />
        <text x={P} y={H - 2} fill={C.mut} fontSize="10">day 1</text>
        <text x={W - P} y={H - 2} textAnchor="end" fill={C.mut} fontSize="10">day {pts.length}</text>
      </svg>
      <div style={{ display: 'flex', gap: 18, marginTop: 8, fontSize: 11.5, color: 'var(--sub)' }}>
        <span><i style={{ display: 'inline-block', width: 10, height: 3, background: '#c8623d', borderRadius: 2, verticalAlign: 'middle' }} /> exception run-rate (derived)</span>
        <span><i style={{ display: 'inline-block', width: 10, height: 3, background: '#8e8e93', borderRadius: 2, verticalAlign: 'middle' }} /> 7-day moving avg</span>
      </div>
    </article>
  )
}
