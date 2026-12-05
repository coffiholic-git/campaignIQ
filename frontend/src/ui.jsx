import { useCallback, useEffect, useState } from 'react'

export const CHANNELS = ['email', 'social', 'search', 'display', 'content']

const money = new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 })
const moneyExact = new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 2 })
export const fmt = {
  money: (v) => (v == null ? '—' : money.format(v)),
  exact: (v) => (v == null ? '—' : moneyExact.format(v)),
  num: (v) => (v == null ? '—' : v.toLocaleString('en-IN')),
  pct: (v) => (v == null ? '—' : `${v}%`),
}

export function useLoad(loader, deps) {
  const [state, setState] = useState({ data: null, error: '' })
  const [version, setVersion] = useState(0)
  useEffect(() => {
    let live = true
    loader().then(
      (data) => live && setState({ data, error: '' }),
      (e) => live && setState({ data: null, error: e.message }),
    )
    return () => { live = false }
  }, [...deps, version])
  const reload = useCallback(() => setVersion((v) => v + 1), [])
  return { ...state, reload }
}

export const ErrorText = ({ children }) => children ? <p className="error" role="alert">{children}</p> : null

export function Field({ label, children }) {
  return <label className="field"><span>{label}</span>{children}</label>
}

export function Select({ options, ...props }) {
  return (
    <select {...props}>
      {options.map((o) => <option key={o} value={o}>{o.replace('_', ' ')}</option>)}
    </select>
  )
}

// Uncontrolled form: onSubmit receives the field values; the button is disabled while saving.
export function Form({ onSubmit, submit, children, className = 'grid', resetOnSuccess = false }) {
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  async function handle(e) {
    e.preventDefault()
    const form = e.currentTarget
    setBusy(true)
    setError('')
    try {
      await onSubmit(Object.fromEntries(new FormData(form)))
      if (resetOnSuccess) form.reset()
    } catch (err) {
      setError(err.message)
    } finally {
      setBusy(false)
    }
  }
  return (
    <form className={className} onSubmit={handle}>
      {children}
      <div className="actions"><button disabled={busy}>{busy ? 'Working…' : submit}</button></div>
      <ErrorText>{error}</ErrorText>
    </form>
  )
}

export function Kpis({ totals }) {
  const items = [
    ['Revenue', fmt.money(totals.revenue)], ['Spend', fmt.money(totals.spend)],
    ['ROI', fmt.pct(totals.roi)], ['Impressions', fmt.num(totals.impressions)],
    ['CTR', fmt.pct(totals.ctr)], ['Conversions', fmt.num(totals.conversions)],
    ['Conversion rate', fmt.pct(totals.conversion_rate)], ['Cost per conversion', fmt.exact(totals.cpa)],
  ]
  return (
    <div className="kpis">
      {items.map(([label, value]) => (
        <div className="card" key={label}><small>{label}</small><strong>{value}</strong></div>
      ))}
    </div>
  )
}
