import { useEffect, useState } from 'react'
import { api } from './api.js'
import Plate from './Plate.jsx'
import RouteDetail from './RouteDetail.jsx'


function Search({onOpen}){
    const[origin, setOrigin] = useState('')
    const[destination, setDestination] = useState('')
    const[routes, setRoutes] = useState(null)
    const[error, setError] = useState('')

    async function search(e){
        e?.preventDefault()
        try {
           setRoutes(await api(`/routes/?origin=${encodeURIComponent(origin)}&destination=${encodeURIComponent(destination)}`))
           setError('')
        }catch (err) {setError(err.message) }
    }
    useEffect(() => {search()}, [])

    return(
        <>
      <h1 className="h2 fw-bold mb-3">What does the matatu cost today?</h1>
      <form onSubmit={search} className="row g-2 mb-4">
        <div className="col-sm"><input className="form-control" placeholder="From (e.g. Rongai)" value={origin} onChange={e => setOrigin(e.target.value)} /></div>
        <div className="col-sm"><input className="form-control" placeholder="To (e.g. CBD)" value={destination} onChange={e => setDestination(e.target.value)} /></div>
        <div className="col-sm-auto"><button className="btn btn-plate w-100">Find routes</button></div>
      </form>
      {error && <div className="alert alert-danger">{error}</div>}
      {routes && routes.length === 0 && <p>No route matches yet. Try a shorter place name, or add the route in the admin page.</p>}
      <div className="d-grid gap-2">
        {routes?.map(r => (
          <div key={r.id} className="route-row rounded p-3 d-flex justify-content-between align-items-center gap-3"
            role="button" tabIndex={0} onClick={() => onOpen(r.id)} onKeyDown={e => e.key === 'Enter' && onOpen(r.id)}>
            <div>
              <div className="fw-semibold">{r.origin} to {r.destination}</div>
              <div className="text-secondary small">{r.sacco_name || 'Sacco not added yet'}{r.boarding_point && ` · Board at ${r.boarding_point}`}</div>
            </div>
            <div className="d-flex gap-2">
              <Plate label="peak" value={r.typical_peak_fare ?? r.official_peak_fare} />
              <Plate label="off-peak" value={r.typical_off_peak_fare ?? r.official_off_peak_fare} />
            </div>
          </div>
        ))}
      </div>
    </>
  )
}

export default function App() {
  const [routeId, setRouteId] = useState(null)   // null = show the search page

  return (
    <>
      <nav className="navbar bg-white border-bottom">
        <div className="container"><span className="brand" onClick={() => setRouteId(null)}>Matatu Guide</span></div>
      </nav>
      <main className="container py-4" style={{ maxWidth: 760 }}>
        {routeId === null ? <Search onOpen={setRouteId} /> : <RouteDetail id={routeId} onBack={() => setRouteId(null)} />}
      </main>
    </>
  )
}
