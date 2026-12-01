export default function Nav({ repo }) {
  return (
    <nav>
      <div className="logo">G</div>
      <div className="brand">
        <b>Vedant Konde</b>
        <span>BFSI · AI RISK &amp; GOVERNANCE</span>
      </div>
      <div className="sp"></div>
      <div className="pill"><i className="dot"></i>SEED 42 · PIPELINE VERIFIED</div>
      <a className="ghbtn" href={repo} target="_blank" rel="noopener noreferrer">GitHub</a>
    </nav>
  )
}
