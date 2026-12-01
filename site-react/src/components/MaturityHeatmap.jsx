const COL = { 1: '#b03a2a', 2: '#d98a3d', 3: '#c98a4b', 4: '#8a9a5b', 5: '#5f8b5b' }

export default function MaturityHeatmap({ D }) {
  const items = Object.entries(D.controls.maturity).map(([k, v]) => ({
    label: k, short: k.split(' ', 1)[0], sub: k.split(' ', 2)[1] || '', v }))
  return (
    <div className="mat">
      {items.map((m, i) => (
        <div className="mtile" key={i}>
          <div className="n" style={{ color: COL[m.v] }}>{m.v}<small style={{ fontSize: 13, color: 'var(--sub)', fontWeight: 600 }}> /5</small></div>
          <div className="l">{m.short} · {m.sub}</div>
          <div className="bar"><i style={{ width: `${m.v * 20}%`, background: COL[m.v] }} /></div>
        </div>
      ))}
    </div>
  )
}
