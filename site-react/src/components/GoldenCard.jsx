const NAMES = {
  unmasked_pii: 'Unmasked PII',
  hallucinated_entity: 'Hallucinated entity',
  missed_adverse_flag_escalation: 'Missed adverse-flag escalation',
  stale_policy_citation: 'Stale policy citation',
  defensive_misroute: 'Defensive misroute',
}

export default function GoldenCard({ D }) {
  const g = D.golden
  const cl = g.case_level
  const rows = Object.entries(g.per_type)
    .filter(([k]) => k !== 'none')
    .sort((a, b) => b[1].tp - a[1].tp)
  const trio = [
    { v: cl.precision, k: 'precision' },
    { v: cl.recall, k: 'recall' },
    { v: cl.f1, k: 'f1' },
  ]
  return (
    <article className="card c5">
      <div className="ch">
        <h3>Golden-Set Guardrail Benchmark</h3>
        <span className="aux">n={g.n} · seed 42</span>
      </div>
      <div className="trio">
        {trio.map((t, i) => (
          <div key={i}>
            <b className="num">{t.v.toFixed(2)}</b>
            <span>{t.k}</span>
          </div>
        ))}
      </div>
      <table className="ptable">
        <thead>
          <tr><th>violation type</th><th>tp</th><th>precision</th></tr>
        </thead>
        <tbody>
          {rows.map(([k, v]) => (
            <tr key={k}>
              <td className="name">{NAMES[k] || k.replaceAll('_', ' ')}</td>
              <td>{v.tp}</td>
              <td>{v.precision == null ? '—' : v.precision.toFixed(2)}</td>
            </tr>
          ))}
          <tr className="total">
            <td className="name">{g.n} cases</td>
            <td>{cl.tp} tp · {cl.fp} fp</td>
            <td>{cl.f1.toFixed(2)}</td>
          </tr>
        </tbody>
      </table>
      <div className="auxline">8 clean negatives · 0 false positives · 0 false negatives</div>
    </article>
  )
}
