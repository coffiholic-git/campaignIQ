import { Link, useNavigate } from 'react-router-dom'
import { api } from '../api'
import CampaignForm from './CampaignForm'
import { ErrorText, fmt, useLoad } from '../ui'

export default function Campaigns() {
  const { data, error } = useLoad(() => api('/campaigns'), [])
  const navigate = useNavigate()
  return (
    <>
      <h1>Campaigns</h1>
      <section className="card">
        <h2>New campaign</h2>
        <CampaignForm submit="Create campaign" onSave={async (body) => {
          const c = await api('/campaigns', { method: 'POST', body })
          navigate(`/campaigns/${c.id}`)
        }} />
      </section>
      <section className="card scroll">
        <ErrorText>{error}</ErrorText>
        {!data ? !error && <p>Loading…</p> : data.length === 0 ? <p className="muted">No campaigns yet.</p> : (
          <table>
            <thead><tr><th>Name</th><th>Channel</th><th>Status</th><th>Budget</th><th>Start</th><th>End</th></tr></thead>
            <tbody>{data.map((c) => (
              <tr key={c.id}>
                <td><Link to={`/campaigns/${c.id}`}>{c.name}</Link></td><td>{c.channel}</td><td>{c.status}</td>
                <td>{fmt.money(c.budget)}</td><td>{c.start_date}</td><td>{c.end_date || '—'}</td>
              </tr>
            ))}</tbody>
          </table>
        )}
      </section>
    </>
  )
}
