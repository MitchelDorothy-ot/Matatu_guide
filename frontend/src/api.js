export async function api(path, {method = 'GET', body} = {}) {
  const res = await fetch('api' + path, {
    method,
    headers: { 'Content-Type': 'application/json' },
    body: body ? JSON.stringify(body) : undefined,
  })
  const data = await res.json().catch(() => ({}))
  if (!res.ok) {
    const msg = data.error || Object.entries(data).map(([k, v]) => `${k}: ${[].concat(v)[0]}`)[0]
    throw new Error(msg || 'Something went wrong. Try again later.')
  }
  return data
}