const band = v => (v <= 2 ? 'lo' : v === 3 ? 'mid' : 'hi')

export default function MaturityMeters({ D }) {
  const items = Object.entries(D.controls.maturity).map(([k, v]) => {
    const sp = k.indexOf(' ')
    return { code: k.slice(0, sp), name: k.slice(sp + 1), v }
  })
  return (
    <div className="mat">
      {items.map(m => (
        <div className="mrow" key={m.code}>
          <div className="lab"><b>{m.code}</b>{m.name}</div>
          <div className={`seg ${band(m.v)}`} role="img"
            aria-label={`${m.code} maturity: ${m.v} out of 5`}>
            {[1, 2, 3, 4, 5].map(i => <i key={i} className={i <= m.v ? 'on' : ''} />)}
          </div>
          <div className="sc num">{m.v}<span>/5</span></div>
        </div>
      ))}
    </div>
  )
}
