import { useEffect, useState } from 'react'
import { api } from './api.js'
import Plate from './Plate.jsx'
import TipForm from './TipForm.jsx'

const EMPTY = { contributor_name: '', contributor_phone: '', amount_paid: '', time_of_day: 'peak', notes: '' }


export default function RouteDetail({ id, onBack }) {
  const [route, setRoute] = useState(null)
  const [form, setForm] = useState(EMPTY)
  const [voterPhone, setVoterPhone] = useState('')
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [tipFor, setTipFor] = useState(null)

  useEffect(() => { api(`/routes/${id}/`).then(setRoute).catch(e => setError(e.message)) }, [id])

  async function submitReport(e) {
    e.preventDefault()
    const body = { ...form }
    if (!body.contributor_name.trim()) delete body.contributor_name   // Django then uses "Anonymous Commuter"
    try {
      setRoute(await api(`/routes/${id}/reports/`, { method: 'POST', body }))
      setForm({ ...form, amount_paid: '', notes: '' })
      setError(''); setNotice('Thank you! Your fare has been added.')
    } catch (err) { setError(err.message); setNotice('') }
  }

  async function vote(reportId, agrees) {
    if (!voterPhone) { setError('Enter your phone number above the reports first.'); return }
    try {
      setRoute(await api(`/reports/${reportId}/verify/`, { method: 'POST', body: { phone: voterPhone, agrees } }))
      setError(''); setNotice('Your vote was saved.')
    } catch (err) { setError(err.message); setNotice('') }
  }

  if (!route) return error ? <div className="alert alert-danger">{error}</div> : <p>Loading route…</p>

  return (
    <>
      <button className="btn btn-link p-0 mb-2" onClick={onBack}>← Back to search</button>
      <h1 className="h3 fw-bold">{route.origin} to {route.destination}</h1>
      <p className="text-secondary">
        {route.sacco_name || 'Sacco not added yet'}
        {route.route_number && ` · Route ${route.route_number}`}
        {route.boarding_point && ` · Board at ${route.boarding_point}`}
      </p>
      <div className="d-flex gap-2 mb-4">
        <Plate label="peak" value={route.typical_peak_fare ?? route.official_peak_fare} />
        <Plate label="off-peak" value={route.typical_off_peak_fare ?? route.official_off_peak_fare} />
      </div>
      {error && <div className="alert alert-danger">{error}</div>}
      {notice && <div className="alert alert-success">{notice}</div>}

      <h2 className="h5"><i className="bi bi-chat-square-text me-2"></i>Recent fare reports</h2>
      <input className="form-control form-control-sm mb-2" style={{ maxWidth: 320 }} placeholder="Your phone (to confirm or dispute)"
        value={voterPhone} onChange={e => setVoterPhone(e.target.value)} />
      <p className="small text-secondary">Your number is only used to stop double voting. It is never shown to others.</p>
      {route.fare_reports.length === 0 && <p>No reports yet. Be the first to report a fare.</p>}
      <ul className="list-group mb-4">
        {route.fare_reports.map(r => (
          <li key={r.id} className="list-group-item d-flex justify-content-between align-items-center flex-wrap gap-2">
            <span>
              <b>KES {r.amount_paid}</b> · {r.time_of_day === 'peak' ? 'Peak' : 'Off-peak'} · {r.contributor_name}
              <span className="text-secondary small"> · {new Date(r.created_at).toLocaleDateString()}</span>
              {r.notes && <div className="small text-secondary">{r.notes}</div>}
              <div className="small"><span className="ok">{r.verification_count} confirmed</span> · <span className="bad">{r.dispute_count} disputed</span>
                {r.is_flagged && <span className="badge text-bg-danger ms-2">Disputed</span>}</div>
            </span>
            <span className="btn-group btn-group-sm">
              <button className="btn btn-outline-success" onClick={() => vote(r.id, true)}><i className="bi bi-check-lg"></i> Confirm</button>
              <button className="btn btn-outline-danger" onClick={() => vote(r.id, false)}><i className="bi bi-x-lg"></i> Dispute</button>
              <button className="btn btn-outline-dark" onClick={() => setTipFor(tipFor === r.id ? null : r.id)}><i className="bi bi-currency-dollar"></i> Tip</button>
            </span>
            {tipFor === r.id && <div className="w-100"><TipForm reportId={r.id} /></div>}
          </li>
        ))}
      </ul>

      <h2 className="h5"><i className="bi bi-pencil-square me-2"></i>Report the fare you paid</h2>
      <form onSubmit={submitReport} className="row g-2">
        <div className="col-sm-6"><input className="form-control" placeholder="Your name (optional)" value={form.contributor_name}
          onChange={e => setForm({ ...form, contributor_name: e.target.value })} /></div>
        <div className="col-sm-6"><input className="form-control" placeholder="Your phone, e.g. 0712345678" value={form.contributor_phone}
          onChange={e => setForm({ ...form, contributor_phone: e.target.value })} required /></div>
        <div className="col-sm-6"><input className="form-control" type="number" placeholder="Fare paid (KES)" value={form.amount_paid}
          onChange={e => setForm({ ...form, amount_paid: e.target.value })} required /></div>
        <div className="col-sm-6">
          <select className="form-select" value={form.time_of_day} onChange={e => setForm({ ...form, time_of_day: e.target.value })}>
            <option value="peak">Peak (rush hour, rain)</option><option value="off_peak">Off-peak</option>
          </select>
        </div>
        <div className="col-12"><input className="form-control" placeholder="Notes (optional)" value={form.notes}
          onChange={e => setForm({ ...form, notes: e.target.value })} /></div>
        <div className="col-12"><button className="btn btn-plate">Save fare</button></div>
      </form>
    </>
  )
}