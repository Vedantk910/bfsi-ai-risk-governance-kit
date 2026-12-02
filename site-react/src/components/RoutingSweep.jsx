export default function RoutingSweep({ D }) {
  const sweep = D.golden.sweep
  const rec = D.golden.recommended
  const W = 560, H = 214, L = 40, R = 14, T = 22, B = 24
  const xs = sweep.map(s => s.threshold)
  const ys = sweep.map(s => s.false_negative_escalation_rate)
  const xLo = Math.min(...xs), xHi = Math.max(...xs)
  const yHi = Math.max(0.1, Math.ceil(Math.max(...ys) * 1.25 * 10) / 10)
  const X = t => L + (W - L - R) * ((t - xLo) / ((xHi - xLo) || 1))
  const Y = v => T + (H - T - B) * (1 - v / yHi)
  const pts = sweep.map((s, i) => `${X(s.threshold).toFixed(1)},${Y(s.false_negative_escalation_rate).toFixed(1)}`).join(' ')
  const yTicks = [0, 0.1, 0.2, 0.3, 0.4].filter(t => t <= yHi + 1e-9)
  const xTicks = xs
  const atRec = sweep.find(s => s.threshold === rec)
  return (
    <article className="card c5">
      <div className="ch">
        <h3>Confidence-Gated HITL Routing</h3>
        <span className="aux">recommended gate {rec}</span>
      </div>
      <svg className="chart" viewBox={`0 0 ${W} ${H}`}
        role="img"
        aria-label={`false-negative escalation rate versus gate threshold; recommended operating point at ${rec}`}>
        {yTicks.map(t => (
          <g key={t}>
            <line className="gridline" x1={L} x2={W - R} y1={Y(t)} y2={Y(t)} />
            <text className="axis" x={L - 8} y={Y(t) + 3} textAnchor="end">{t}</text>
          </g>
        ))}
        <line className="rec-line" x1={X(rec)} x2={X(rec)} y1={T - 6} y2={H - B} />
        <text className="axis rec" x={X(rec)} y={T - 14} textAnchor="middle">gate {rec}</text>
        <polyline className="sweep-line" points={pts} />
        <text className="axis knee"
          x={W - R} y={Y(Math.max(...ys)) + 14} textAnchor="end">
          knee · first FN-escalation at {sweep[sweep.length - 1].threshold}
        </text>
        {sweep.map((s, i) => (
          <circle key={i}
            cx={X(s.threshold)} cy={Y(s.false_negative_escalation_rate)} r="3.4"
            className={s.threshold === rec ? 'pt rec' : 'pt'} />
        ))}
        {xTicks.map(t => (
          <text key={t} className="axis" x={X(t)} y={H - B + 15} textAnchor="middle">
            {t.toFixed(2)}
          </text>
        ))}
      </svg>
      <div className="legend">
        <span><i style={{ background: 'var(--rust)' }}></i>false-negative escalation rate</span>
        <span><i className="dot" style={{ background: 'var(--ok)' }}></i>recommended operating point</span>
      </div>
      <p className="note">
        Auto-clear is allowed only while the maximum detection confidence stays
        below the gate. At <b>{rec}</b>, {atRec ? atRec.auto_clear_share : '—'} of clean
        cases clear automatically, with zero false-negative escalation on the
        golden set.
      </p>
    </article>
  )
}
