import Nav from './components/Nav.jsx'
import Hero from './components/Hero.jsx'
import MaturityHeatmap from './components/MaturityHeatmap.jsx'
import KriChart from './components/KriChart.jsx'
import GoldenCard from './components/GoldenCard.jsx'
import RoutingSweep from './components/RoutingSweep.jsx'
import ExceptionsHBar from './components/ExceptionsHBar.jsx'
import { useData } from './useData.js'

export default function App() {
  const { D, err } = useData()
  if (err) {
    return (
      <>
        <Nav repo="" />
        <main>
          <div className="card"><b>Could not load pipeline data</b>
            <p className="sub">{String(err)} - run <code>python src/build_showcase.py</code> first.</p>
          </div>
        </main>
      </>
    )
  }
  if (!D) return <div className="foot"><span>Loading pipeline data…</span></div>

  const led = [
    { n: D.ledger.rows, l: 'SHA-256 hash-chained rows' },
    { n: D.ledger.genesis, l: 'genesis prev_hash' },
    { n: D.ledger.status, l: 'chain re-verification' },
  ]

  return (
    <>
      <Nav repo={D.repo} />
      <main>
        <Hero D={D} />

        <section className="sect">
          <div className="kick">DOMAIN MATURITY</div>
          <h2>Where the control environment stands today</h2>
          <div className="lead">Auto-test pass-share weighted, 1-5. D2 Access Control / SoD is
            the weakest domain - the kit's primary remediation target.</div>
          <MaturityHeatmap D={D} />
        </section>

        <section className="sect">
          <div className="kick">CONTROL PERFORMANCE</div>
          <h2>Exceptions, guardrail benchmark and HITL routing</h2>
          <div className="lead">Every series loads live from the pipeline outputs - the
            KRI is a deterministic 30-day derivation, not invented data.</div>
          <div className="grid">
            <KriChart D={D} />
            <GoldenCard D={D} />
            <RoutingSweep D={D} />
            <ExceptionsHBar D={D} />
          </div>
        </section>

        <section className="sect">
          <div className="kick">AUDIT-TRAIL INTEGRITY</div>
          <h2>Tamper-evident ledger</h2>
          <div className="lead">{D.ledger.tamper_demo}. Re-verified after every run.</div>
          <div className="led">
            {led.map((t, i) => (
              <div className="ltile" key={i}>
                <div className="n">{t.n}</div>
                <div className="l">{t.l}</div>
              </div>
            ))}
          </div>
        </section>

        <section className="sect">
          <div className="kick">30 / 60 / 90 REMEDIATION</div>
          <h2>What the findings convert into</h2>
          <div className="lead">Sequenced from the gap report - each phase names the
            concrete control moves, not aspirations.</div>
          <div className="road">
            {D.roadmap.map((r, i) => (
              <div className="rcol" key={i}>
                <h4>{r.phase}</h4>
                <ul>{r.items.map((it, j) => <li key={j}>{it}</li>)}</ul>
              </div>
            ))}
          </div>
        </section>

        <section className="cta">
          <div className="ck">REPRODUCIBLE IN ONE PASS</div>
          <h2>Every figure on this page is a pipeline artifact.</h2>
          <p>seed=42, deterministic regeneration, pytest-verified, hash-chained.
            Clone it, run it, audit it.</p>
          <a className="btn pri" href={D.repo} target="_blank" rel="noopener noreferrer">View repository</a>
          <a className="btn sec" href={D.repo} target="_blank" rel="noopener noreferrer">Run the pipeline</a>
        </section>

        <footer className="foot">
          <div><b>{D.author}</b><span>BFSI · AI Risk &amp; Governance Kit</span></div>
          <div><span>{D.tests}</span></div>
          <a href={D.repo} target="_blank" rel="noopener noreferrer">Repository</a>
        </footer>
      </main>
    </>
  )
}
