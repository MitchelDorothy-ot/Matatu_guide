import { useState } from 'react'
import { api } from './api.js'

export default function TipForm({ reportId }) {
  const [phone, setPhone] = useState('')
  const [amount, setAmount] = useState(20)
  const [msg, setMsg] = useState('')
  const [busy, setBusy] = useState(false)

  async function send(e) {
    e.preventDefault()
    setBusy(true); setMsg('')
    try {
      const tip = await api(`/reports/${reportId}/tip/`, { method: 'POST', body: { sender_phone: phone, amount } })
      setMsg('Check your phone and enter your M-Pesa PIN.')
      for (let i = 0; i < 10; i++) {            // check for up to 30 seconds
        await new Promise(r => setTimeout(r, 3000))
        const t = await api(`/tips/${tip.id}/`)
        if (t.status === 'SUCCESS') return setMsg(`Tip sent. M-Pesa receipt: ${t.mpesa_receipt_number}`)
        if (t.status === 'FAILED') return setMsg('The payment was cancelled or failed.')
      }
      setMsg('Still waiting for M-Pesa. Check your messages in a minute.')
    } catch (err) { setMsg(err.message) }
    finally { setBusy(false) }
  }

  return (
    <form onSubmit={send} className="d-flex flex-wrap gap-2 align-items-center mt-2">
      <input className="form-control form-control-sm" style={{ width: 150 }} placeholder="Your M-Pesa number"
        value={phone} onChange={e => setPhone(e.target.value)} required />
      <input className="form-control form-control-sm" style={{ width: 90 }} type="number" min="1" max="500"
        value={amount} onChange={e => setAmount(e.target.value)} />
      <button className="btn btn-sm btn-plate" disabled={busy}>Send tip</button>
      {msg && <div className="small w-100">{msg}</div>}
    </form>
  )
}