import { useEffect, useState } from 'react'

// The pipeline (src/build_showcase.py) emits public/data.json with the
// verified audit + benchmark + ledger figures. The app renders nothing that
// is not a pipeline artifact.
export function useData() {
  const [D, setD] = useState(null)
  const [err, setErr] = useState(null)
  useEffect(() => {
    fetch('/data.json')
      .then(r => { if (!r.ok) throw new Error(r.status); return r.json() })
      .then(setD)
      .catch(setErr)
  }, [])
  return { D, err }
}
