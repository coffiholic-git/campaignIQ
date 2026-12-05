import { Link } from 'react-router-dom'
import { api } from '../api'
import { Channels, Trend } from '../charts'
import { ErrorText, Kpis, fmt, useLoad } from '../ui'

export default function Dashboard() {
  const { data, error } = useLoad(() => api('/dashboard'), [])
  if (error) return <ErrorText>{error}</ErrorText>
  if (!data) return <p>Loading…</p>
  const customers = Object.values(data.customers).reduce((a, b) => a + b, 0)
  return (
    <>
      <h1>Dashboard</h1>
      <p className="muted">
        All recorded data · {data.campaigns.length} campaigns · {customers} customers
        {customers > 0 && ` (${Object.entries(data.customers).map(([s, n]) => `${n} ${s}`).join(', ')})`}
      </p>
      <Kpis totals={data.totals} />
      <div className="two"><Trend data={data.daily} /><Channels data={data.channels} /></div>
      <section className="card scroll">
        <h2>Campaign performance</h2>
        {data.campaigns.length === 0 ? <p>No campaigns yet. <Link to="/campaigns">Create one</Link>.</p> : (
          <table>
            <thead><tr><th>Campaign</th><th>Status</th><th>Budget</th><th>Spend</th><th>Revenue</th><th>CTR</th><th>ROI</th></tr></thead>
            <tbody>{data.campaigns.map((c) => (
              <tr key={c.id}>
                <td><Link to={`/campaigns/${c.id}`}>{c.name}</Link></td><td>{c.status}</td>
                <td>{fmt.money(c.budget)}</td><td>{fmt.money(c.spend)}</td><td>{fmt.money(c.revenue)}</td>
                <td>{fmt.pct(c.ctr)}</td><td>{fmt.pct(c.roi)}</td>
              </tr>
            ))}</tbody>
          </table>
        )}
      </section>
    </>
  )
}
