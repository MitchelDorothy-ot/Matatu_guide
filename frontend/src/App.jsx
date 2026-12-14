import { useEffect, useState } from 'react'
import { api } from './api.js'
import Plate from './Plate.jsx'
import RouteDetail from './RouteDetail.jsx'

function Matatu() {
  return (
    <svg viewBox="0 0 320 140" role="img" aria-label="Illustration of a matatu" className="hero-matatu">
      <rect x="10" y="30" width="265" height="82" rx="14" fill="#FFC400" stroke="#16202A" strokeWidth="4" />
      <rect x="265" y="52" width="45" height="60" rx="9" fill="#FFC400" stroke="#16202A" strokeWidth="4" />
      <rect x="272" y="58" width="30" height="22" rx="4" fill="#cfe8f5" stroke="#16202A" strokeWidth="3" />
      {[24, 72, 120, 168, 216].map(x => (
        <rect key={x} x={x} y="40" width="40" height="28" rx="4" fill="#cfe8f5" stroke="#16202A" strokeWidth="3" />
      ))}
      <rect x="10" y="76" width="265" height="9" fill="#16202A" />
      <rect x="112" y="88" width="82" height="19" rx="3" fill="#fff" stroke="#16202A" strokeWidth="2" />
      <text x="153" y="102" textAnchor="middle" fontSize="13" fontWeight="800" fill="#16202A">NAULI</text>
      {[70, 225].map(x => (
        <g key={x}><circle cx={x} cy="114" r="19" fill="#16202A" /><circle cx={x} cy="114" r="7" fill="#ddd" /></g>
      ))}
    </svg>
  )
}

function Hero() {
  return (
    <section className="hero rounded-4 p-4 p-md-5 mb-4">
      <div className="row align-items-center g-4">
        <div className="col-md-7">
          <span className="badge hero-badge mb-3"><i className="bi bi-geo-alt-fill me-1"></i>Nairobi</span>
          <h1 className="display-6 fw-bold mb-2">Know the fare before you board.</h1>
          <p className="mb-0 hero-sub">Nauli shows what matatus really cost on your route, reported and checked by fellow commuters.</p>
        </div>
        <div className="col-md-5"><Matatu /></div>
      </div>
    </section>
  )
}

const STEPS = [
  ['bi-search', 'Find your route', 'Enter where you are going from and to.'],
  ['bi-cash-stack', 'See the typical fare', 'Peak and off-peak, from real commuter reports.'],
  ['bi-hand-thumbs-up', 'Confirm or dispute', 'Help keep the fares honest.'],
]

function Steps() {
  return (
    <section className="row g-3 mt-4 text-center">
      {STEPS.map(([icon, title, text]) => (
        <div key={title} className="col-md-4">
          <span className="step-icon mb-2"><i className={`bi ${icon}`}></i></span>
          <div className="fw-semibold">{title}</div>
          <div className="small text-secondary">{text}</div>
        </div>
      ))}
    </section>
  )
}

function Search({ onOpen }) {
  const [origin, setOrigin] = useState('')
  const [destination, setDestination] = useState('')
  const [routes, setRoutes] = useState(null)
  const [error, setError] = useState('')

  async function search(e) {
    e?.preventDefault()
    try {
      setRoutes(await api(`/routes/?origin=${encodeURIComponent(origin)}&destination=${encodeURIComponent(destination)}`))
      setError('')
    } catch (err) { setError(err.message) }
  }
  useEffect(() => { search() }, [])

  return (
    <>
      <form onSubmit={search} className="row g-2 mb-4">
        <div className="col-sm">
          <div className="input-group">
            <span className="input-group-text bg-white"><i className="bi bi-geo-alt"></i></span>
            <input className="form-control" placeholder="From (e.g. Rongai)" value={origin} onChange={e => setOrigin(e.target.value)} />
          </div>
        </div>
        <div className="col-sm">
          <div className="input-group">
            <span className="input-group-text bg-white"><i className="bi bi-flag"></i></span>
            <input className="form-control" placeholder="To (e.g. CBD)" value={destination} onChange={e => setDestination(e.target.value)} />
          </div>
        </div>
        <div className="col-sm-auto"><button className="btn btn-plate w-100"><i className="bi bi-search me-1"></i>Find routes</button></div>
      </form>
      {error && <div className="alert alert-danger">{error}</div>}
      {routes && routes.length === 0 && <p>No route matches yet. Try a shorter place name, or add the route in the admin page.</p>}
      <div className="d-grid gap-2">
        {routes?.map(r => (
          <div key={r.id} className="route-row rounded p-3 d-flex justify-content-between align-items-center gap-3"
            role="button" tabIndex={0} onClick={() => onOpen(r.id)} onKeyDown={e => e.key === 'Enter' && onOpen(r.id)}>
            <div className="d-flex align-items-center gap-3">
              <i className="bi bi-bus-front route-icon"></i>
              <div>
                <div className="fw-semibold">{r.origin} <i className="bi bi-arrow-right mx-1"></i> {r.destination}</div>
                <div className="text-secondary small">{r.sacco_name || 'Sacco not added yet'}{r.boarding_point && ` · Board at ${r.boarding_point}`}</div>
              </div>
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
      <nav className="navbar bg-white border-bottom shadow-sm">
        <div className="container">
          <span className="brand" onClick={() => setRouteId(null)}><i className="bi bi-bus-front-fill me-2"></i>Nauli</span>
          <span className="text-secondary small d-none d-sm-inline">Nairobi matatu routes and fares</span>
        </div>
      </nav>
      <main className="container py-4" style={{ maxWidth: 860 }}>
        {routeId === null
          ? <><Hero /><Search onOpen={setRouteId} /><Steps /></>
          : <RouteDetail id={routeId} onBack={() => setRouteId(null)} />}
      </main>
      <footer className="footer text-center py-4">Nauli · fares are reported and verified by commuters</footer>
    </>
  )
}