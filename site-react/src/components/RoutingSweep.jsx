const C = { acc: '#c8623d', co: '#b03a2a', mut: '#8a8073', gr: '#5f8b5b' }

export default function RoutingSweep({ D }) {
  const sweep = D.golden.sweep
  const rec = D.golden.recommended
  const W = 560, H = 220, P = 34
  const xs = sweep.map(s => s.threshold)
  const ys = sweep.map(s => s.false_negative_escalation_rate)
  const xLo = Math.min(...xs), xHi = Math.max(...xs)
  const yHi = Math.max(0.1, Math.max(...ys) * 1.3)
  const X = t => P + (W - 2 * P) * (t - xLo) / ((xHi - xLo) || 1)
  const Y = v => H - P - (H - 2 * P) * (v / (yHi || 1))
  const pts = sweep.map((s, i) => `${X(s.threshold).toFixed(1)},${Y(s.false_negative_escalation_rate).toFixed(1)}`).join(' ')
  const ac = sweep.map(s => s.auto_clear_share)
  const acPts = sweep.map((s, i) => `${X(s.threshold).toFixed(1)},${Y(Math.min(s.auto_clear_share, 1)).toFixed(1)}`).join(' ')

  return (
    <article className="card s5">
      <header>
        <span className="ttl">Confidence-gated HITL routing</span>
        <span className="chip g">rec gate {rec}</span>
      </header>
      <svg className="sweep" viewBox={`0 0 ${W} ${H}`} role="img" aria-label="routing sweep">
        <line x1={P} y1={H - P} x2={W - P} y2={H - P} stroke="rgba(70,55,35,.25)" />
        <line x1={P} y1={P} x2={P} y2={H - P} stroke="rgba(70,55,35,.25)" />
        <line x1={X(rec)} y1={P} x2={X(rec)} y2={H - P} stroke={C.gr} strokeDasharray="5 4" strokeWidth="1.6" />
        <text x={X(rec)} y={P - 8} textAnchor="middle" fill={C.gr} fontSize="10" fontWeight="700">
          {rec}
        </text>
        <polyline points={pts} fill="none" stroke={C.acc} strokeWidth="2.4" />
        {sweep.map((s, i) => (
          <circle key={i} cx={X(s.threshold)} cy={Y(s.false_negative_escalation_rate)}
            r="3.4" fill={s.threshold === rec ? C.gr : C.acc} />
        ))}
        {[0.05, 0.1, 0.2, 0.3, 0.4, 0.5].filter(t => t <= xHi).map(t => (
          <text key={t} x={X(t)} y={H - P + 14} textAnchor="middle" fill={C.mut} fontSize="9.5">{t.toFixed(2)}</text>
        ))}
        <text x={P - 8} y={(P + H - P) / 2} textAnchor="end" fill={C.mut} fontSize="9.5"
          transform={`rotate(-90 ${P - 8} ${(P + H - P) / 2})`}>FN-esc rate</text>
      </svg>
      <div style={{ display: 'flex', gap: 18, marginTop: 8, fontSize: 11.5, color: 'var(--sub)' }}>
        <span><i style={{ display: 'inline-block', width: 10, height: 3, background: '#c8623d', borderRadius: 2, verticalAlign: 'middle' }} /> false-negative escalation rate vs gate threshold</span>
        <span><i style={{ display: 'inline-block', width: 10, height: 3, background: '#5f8b5b', borderRadius: 2, verticalAlign: 'middle' }} /> recommended operating point</span>
      </div>
      <p style={{ fontSize: 11.5, color: 'var(--sub)', marginTop: 10, lineHeight: 1.5 }}>
        Auto-clear is allowed only while max detection confidence sits
        below the gate; at <b style={{ color: 'var(--tx)' }}>{rec}</b> the
        share of auto-cleared cases is{' '}
        <b style={{ color: 'var(--tx)' }}>{sweep.find(s => s.threshold === rec).auto_clear_share}</b>{' '}
        with zero false-negative escalation on the golden set.
      </p>
    </article>
  )
}
