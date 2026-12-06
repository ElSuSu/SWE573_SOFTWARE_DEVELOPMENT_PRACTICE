import { useEffect, useState } from 'react'
import { api } from './api'

export default function FollowButton({ profileId, token, onLogin }) {
  const [following, setFollowing] = useState(null)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')
  const path = '/api/v1/users/' + profileId + '/follow'

  useEffect(() => {
    if (!token) return
    const request = new AbortController()
    api(path, { token, signal: request.signal })
      .then((result) => setFollowing(result.following))
      .catch((err) => { if (!request.signal.aborted) setError(err.message) })
    return () => request.abort()
  }, [path, token])

  async function toggle() {
    if (!token) { onLogin(); return }
    setSaving(true)
    setError('')
    try {
      const result = await api(path, { method: following ? 'DELETE' : 'PUT', token })
      setFollowing(result.following)
    } catch (err) {
      setError(err.message)
    } finally {
      setSaving(false)
    }
  }

  return <div>
    <button type="button" className="portal-outline" onClick={toggle}
      disabled={saving || Boolean(token && following === null)}>
      {following ? 'Unfollow' : 'Follow'}
    </button>
    {error && <p role="alert">{error}</p>}
  </div>
}
