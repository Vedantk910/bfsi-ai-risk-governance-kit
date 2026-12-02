import { useEffect } from 'react'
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

  // One orchestrated reveal: the masthead sequence, run once on mount.
  useEffect(() => {
    if (!D) return
    const t = setTimeout(() => {
      document.querySelectorAll('.reveal').forEach(el => el.classList.add('in'))
    }, 40)
    return () => clearTimeout(t)
  }, [D])

  if (err) {
    return (
      <>
        <Nav repo="" />
        <main>
          <div className="state">
            <div className="msg">Could not load pipeline data</div>
            <div className="hint">
              {String(err)} — regenerate the feed with{' '}
              <code>python src/build_showcase.py</code>, then reload.
            </div>
          </div>
        </main>
      </>
    )
  }
  if (!D) {
    return (
      <>
        <Nav repo="" />
        <main>
          <div className="state">
            <div className="spin" aria-hidden="true"></div>
            <div className="msg">Loading pipeline data…</div>
          </div>
        </main>
      </>
    )
  }

  return (
    <>
      <a className="skip" href="#content">Skip to content</a>
      <Nav repo={D.repo} />
      <main id="content">
        <Hero D={D} />

        <section className="sect" id="maturity">
          <header className="shead">
            <span className="idx">01</span>
            <div>
              <h2>Where the control environment stands</h2>
              <p className="lede">
                Maturity is weighted by automated test pass-share, scored 1–5.
                D2 (access control &amp; segregation of duties) is the weakest
                domain — the kit’s primary remediation target.
              </p>
            </div>
          </header>
          <div className="srule"></div>
          <MaturityHeatmap D={D} />
        </section>

        <section className="sect" id="controls">
          <header className="shead">
            <span className="idx">02</span>
            <div>
              <h2>Control performance</h2>
              <p className="lede">
                Every series loads live from the pipeline outputs — the KRI is a
                deterministic 30-day derivation, not invented data.
              </p>
            </div>
          </header>
          <div className="srule"></div>
          <div className="grid">
            <KriChart D={D} />
            <GoldenCard D={D} />
            <RoutingSweep D={D} />
            <ExceptionsHBar D={D} />
          </div>
        </section>

        <section className="sect" id="remediation">
          <header className="shead">
            <span className="idx">03</span>
            <div>
              <h2>30 / 60 / 90 remediation</h2>
              <p className="lede">
                Sequenced from the gap report — each phase names the concrete
                control moves, not aspirations.
              </p>
            </div>
          </header>
          <div className="srule"></div>
          <div className="road">
            {D.roadmap.map((r, i) => (
              <div className={`col d${i + 1}`} key={r.phase}>
                <div className="ph">{r.phase}</div>
                <ul>
                  {r.items.map((it, j) => <li key={j}>{it}</li>)}
                </ul>
              </div>
            ))}
          </div>
        </section>

        <section className="cta">
          <div className="l">
            <h2>Every figure on this page is a pipeline artifact.</h2>
            <p>
              seed=42, deterministic regeneration, pytest-verified, hash-chained.
              Clone it, run it, audit it.
            </p>
          </div>
          <div className="acts">
            <a className="btn pri" href={D.repo} target="_blank" rel="noopener noreferrer">
              View the repository
            </a>
            <a className="btn sec"
              href={`${D.repo}/blob/main/README.md`}
              target="_blank" rel="noopener noreferrer">
              Read the quickstart
            </a>
          </div>
        </section>

        <footer>
          <div className="who">
            <b>{D.author}</b>
            <span>BFSI · AI Risk &amp; Governance Kit</span>
          </div>
          <div className="tests"><i aria-hidden="true"></i>{D.tests}</div>
          <a href={D.repo} target="_blank" rel="noopener noreferrer">Repository</a>
        </footer>
      </main>
    </>
  )
}
