const BASE = import.meta.env.VITE_API_URL || ''

export async function api(path, { method = 'GET', body } = {}) {
  const headers = {}
  if (body) headers['Content-Type'] = 'application/json'
  let res
  try {
    res = await fetch(`${BASE}/api${path}`, { method, headers, body: body && JSON.stringify(body) })
  } catch {
    throw new Error('Cannot reach the server. Is the backend running?')
  }
  if (res.status === 204) return null
  const data = await res.json().catch(() => null)
  if (!res.ok) {
    const d = data?.detail
    const message = Array.isArray(d)
      ? d.map((e) => `${e.loc.slice(1).join('.')} ${e.msg}`.trim()).join('; ')
      : d
    throw new Error(message || `Request failed (${res.status})`)
  }
  return data
}
