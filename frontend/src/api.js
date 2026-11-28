export const API_BASE = (import.meta.env.VITE_API_BASE_URL ?? (import.meta.env.DEV ? 'http://localhost:8000' : '')).replace(/\/$/, '')

export async function api(path, { method = 'GET', token, body, signal } = {}) {
  const headers = {}
  if (token) headers.Authorization = 'Bearer ' + token
  if (body !== undefined && !(body instanceof FormData)) headers['Content-Type'] = 'application/json'
  const response = await fetch(API_BASE + path, {
    method, headers, body: body instanceof FormData ? body : body === undefined ? undefined : JSON.stringify(body), signal,
  })
  if (!response.ok) {
    const result = await response.json().catch(() => ({}))
    const detail = result.detail
    throw new Error(typeof detail === 'string' ? detail : 'Request failed (' + response.status + ')')
  }
  return response.status === 204 ? null : response.json()
}

export function mediaUrl(path) {
  if (!path) return ''
  if (path.startsWith('/media/')) return API_BASE + path
  return path
}
