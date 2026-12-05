import { useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import { api } from '../api'
import { Trend } from '../charts'
import CampaignForm from './CampaignForm'
import { ErrorText, Field, Form, Kpis, fmt, useLoad } from '../ui'

const METRIC_FIELDS = [['impressions', 'Impressions', 1], ['clicks', 'Clicks', 1], ['conversions', 'Conversions', 1],
  ['spend', 'Spend (₹)', 0.01], ['revenue', 'Revenue (₹)', 0.01]]

export default function CampaignDetail() {
  const { id } = useParams()
  return <Detail key={id} id={id} />
}

function Detail({ id }) {
  const navigate = useNavigate()
  const path = `/campaigns/${id}`
  const { data, error, reload } = useLoad(() => api(path), [id])
  const [insights, setInsights] = useState('')
  const [actionError, setActionError] = useState('')
  if (error) return <ErrorText>{error}</ErrorText>
  if (!data) return <p>Loading…</p>
  const { campaign, totals, metrics } = data

  async function remove(url, question, after) {
    if (!window.confirm(question)) return
    try {
      await api(url, { method: 'DELETE' })
      setInsights('')
      after()
    } catch (e) {
      setActionError(e.message)
    }
  }

  return (
    <>
      <h1>{campaign.name}</h1>
      <p className="muted">{campaign.channel} · {campaign.status} · budget {fmt.money(campaign.budget)}</p>
      <ErrorText>{actionError}</ErrorText>
      <Kpis totals={totals} />
      <Trend data={metrics} />

      <section className="card">
        <h2>AI insights</h2>
        <p className="muted">Sends this campaign's details and performance numbers to Groq. Check suggestions before acting on them.</p>
        {metrics.length === 0 ? <p>Add performance data first.</p> : (
          <Form className="stack" submit="Generate insights" onSubmit={async () => {
            setInsights('')
            setInsights((await api(`/ai${path}/insights`, { method: 'POST' })).insights)
          }} />
        )}
        {insights && <pre>{insights}</pre>}
      </section>

      <section className="card scroll">
        <h2>Daily performance</h2>
        <p className="muted">Saving a date that already exists replaces that day's numbers.</p>
        <Form submit="Save day" resetOnSuccess onSubmit={async (v) => {
          const body = { day: v.day }
          METRIC_FIELDS.forEach(([k]) => { body[k] = Number(v[k]) })
          await api(`${path}/metrics`, { method: 'PUT', body })
          setInsights('')
          reload()
        }}>
          <Field label="Date"><input name="day" type="date" required /></Field>
          {METRIC_FIELDS.map(([k, label, step]) => (
            <Field key={k} label={label}><input name={k} type="number" min="0" step={step} required /></Field>
          ))}
        </Form>
        {metrics.length > 0 && (
          <table>
            <thead><tr><th>Date</th>{METRIC_FIELDS.map(([k, label]) => <th key={k}>{label}</th>)}<th /></tr></thead>
            <tbody>{[...metrics].reverse().map((m) => (
              <tr key={m.id}>
                <td>{m.day}</td>{METRIC_FIELDS.map(([k]) => <td key={k}>{fmt.num(m[k])}</td>)}
                <td><button className="link danger" onClick={() => remove(`${path}/metrics/${m.id}`, `Delete data for ${m.day}?`, reload)}>Delete</button></td>
              </tr>
            ))}</tbody>
          </table>
        )}
      </section>

      <section className="card">
        <h2>Edit campaign</h2>
        <CampaignForm initial={campaign} submit="Save changes" onSave={async (body) => {
          await api(path, { method: 'PUT', body })
          setInsights('')
          reload()
        }} />
        <button className="link danger" onClick={() => remove(path, 'Delete this campaign and its data?', () => navigate('/campaigns'))}>
          Delete campaign
        </button>
      </section>
    </>
  )
}
