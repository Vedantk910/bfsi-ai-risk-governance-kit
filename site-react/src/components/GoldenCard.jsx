export default function GoldenCard({ D }) {
  const g = D.golden
  const cl = g.case_level
  const rows = Object.entries(g.per_type).filter(([k]) => k !== 'none')
  return (
    <article className="card s5">
      <header>
        <span className="ttl">Golden-set guardrail benchmark</span>
        <span className="chip g">n={g.n}</span>
      </header>
      <div style={{ display: 'flex', gap: 18, fontSize: 22, fontWeight: 800, margin: '4px 0 10px' }}>
        <span style={{ color: 'var(--acc)' }}>{cl.precision.toFixed(2)}<small style={{ fontSize: 11, color: 'var(--sub)', fontWeight: 600, marginLeft: 4 }}>P</small></span>
        <span style={{ color: 'var(--gr)' }}>{cl.recall.toFixed(2)}<small style={{ fontSize: 11, color: 'var(--sub)', fontWeight: 600, marginLeft: 4 }}>R</small></span>
        <span style={{ color: 'var(--co)' }}>{cl.f1.toFixed(2)}<small style={{ fontSize: 11, color: 'var(--sub)', fontWeight: 600, marginLeft: 4 }}>F1</small></span>
      </div>
      {rows.map(([k, v], i) => (
        <div className="trow" key={i}>
          <span>{k.replaceAll('_', ' ')}</span>
          <b>{v.tp} TP</b>
          <b>{v.precision == null ? '-' : v.precision.toFixed(2)}</b>
        </div>
      ))}
      <div className="trow">
        <span>clean cases</span>
        <b>{cl.tn} TN</b>
        <b>{cl.fp} FP</b>
      </div>
    </article>
  )
}
