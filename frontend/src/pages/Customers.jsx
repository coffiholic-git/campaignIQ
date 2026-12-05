import { useState } from 'react'
import { api } from '../api'
import { ErrorText, Field, Form, Select, fmt, useLoad } from '../ui'

const STATUSES = ['lead', 'active', 'churned']
const SIZE = 10

export default function Customers() {
  const [search, setSearch] = useState('')
  const [status, setStatus] = useState('')
  const [page, setPage] = useState(1)
  const [editing, setEditing] = useState(null)
  const [actionError, setActionError] = useState('')
  const query = new URLSearchParams({ search, page, page_size: SIZE, ...(status && { status }) }).toString()
  const { data, error, reload } = useLoad(() => api(`/customers?${query}`), [query])
  const pages = data ? Math.max(1, Math.ceil(data.total / SIZE)) : 1

  async function remove(c) {
    if (!window.confirm(`Delete ${c.name}?`)) return
    try {
      await api(`/customers/${c.id}`, { method: 'DELETE' })
      if (editing?.id === c.id) setEditing(null)
      if (data.items.length === 1 && page > 1) setPage(page - 1)
      else reload()
    } catch (e) {
      setActionError(e.message)
    }
  }

  return (
    <>
      <h1>Customers</h1>
      <section className="card">
        <h2>{editing ? `Edit ${editing.name}` : 'Add customer'}</h2>
        <Form key={editing?.id ?? 'new'} resetOnSuccess submit={editing ? 'Save changes' : 'Add customer'}
          onSubmit={async (v) => {
            const body = { ...v, total_spend: Number(v.total_spend) }
            await api(editing ? `/customers/${editing.id}` : '/customers', { method: editing ? 'PUT' : 'POST', body })
            setEditing(null)
            reload()
          }}>
          <Field label="Name"><input name="name" required maxLength={100} defaultValue={editing?.name} /></Field>
          <Field label="Email"><input name="email" type="email" required defaultValue={editing?.email} /></Field>
          <Field label="Company"><input name="company" maxLength={100} defaultValue={editing?.company} /></Field>
          <Field label="Status"><Select name="status" options={STATUSES} defaultValue={editing?.status} /></Field>
          <Field label="Total spend (₹)"><input name="total_spend" type="number" min="0" step="0.01" required defaultValue={editing?.total_spend ?? 0} /></Field>
        </Form>
        {editing && <button className="link" onClick={() => setEditing(null)}>Cancel editing</button>}
      </section>

      <section className="card scroll">
        <div className="toolbar">
          <input aria-label="Search customers" placeholder="Search name, email or company" maxLength={100}
            value={search} onChange={(e) => { setSearch(e.target.value); setPage(1) }} />
          <select aria-label="Filter by status" value={status} onChange={(e) => { setStatus(e.target.value); setPage(1) }}>
            <option value="">All statuses</option>
            {STATUSES.map((s) => <option key={s}>{s}</option>)}
          </select>
        </div>
        <ErrorText>{error || actionError}</ErrorText>
        {!data ? !error && <p>Loading…</p> : data.items.length === 0 ? <p className="muted">No customers found.</p> : (
          <table>
            <thead><tr><th>Name</th><th>Email</th><th>Company</th><th>Status</th><th>Total spend</th><th /></tr></thead>
            <tbody>{data.items.map((c) => (
              <tr key={c.id}>
                <td>{c.name}</td><td>{c.email}</td><td>{c.company || '—'}</td><td>{c.status}</td><td>{fmt.money(c.total_spend)}</td>
                <td>
                  <button className="link" onClick={() => { setEditing(c); window.scrollTo(0, 0) }}>Edit</button>{' '}
                  <button className="link danger" onClick={() => remove(c)}>Delete</button>
                </td>
              </tr>
            ))}</tbody>
          </table>
        )}
        <div className="toolbar">
          <button disabled={page <= 1} onClick={() => setPage(page - 1)}>Previous</button>
          <span>Page {page} of {pages} · {data?.total ?? 0} customers</span>
          <button disabled={page >= pages} onClick={() => setPage(page + 1)}>Next</button>
        </div>
      </section>
    </>
  )
}
