export default function Nav({ repo }) {
  return (
    <nav className="top" aria-label="Primary">
      <div className="in">
        <div className="mark" aria-hidden="true">42</div>
        <div className="bk">
          <b>BFSI AI Risk &amp; Governance</b>
          <span>Vedant Konde</span>
        </div>
        <div className="sp"></div>
        <div className="live"><i aria-hidden="true"></i>seed 42 · pipeline verified</div>
        <a className="gh" href={repo} target="_blank" rel="noopener noreferrer">
          GitHub
          <svg width="11" height="11" viewBox="0 0 12 12" aria-hidden="true">
            <path d="M6 1v10M1 6h10" fill="none" stroke="currentColor" strokeWidth="1.4"
              transform="rotate(45 6 6) translate(0 -1)" />
            <path d="M8.5 1.5 4 6M4 8v2h2" fill="none" stroke="currentColor" strokeWidth="1.4" />
          </svg>
        </a>
      </div>
    </nav>
  )
}
