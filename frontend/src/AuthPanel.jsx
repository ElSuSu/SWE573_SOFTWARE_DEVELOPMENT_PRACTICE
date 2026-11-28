import { useState } from 'react'
import { api } from './api'

export default function AuthPanel({ onSuccess, onClose }) {
  const [mode, setMode] = useState('login')
  const [username, setUsername] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  async function submit(event) {
    event.preventDefault()
    setError('')
    setBusy(true)
    try {
      if (mode === 'register') {
        await api('/api/v1/auth/register', { method: 'POST', body: { username, email, password } })
      }
      const result = await api('/api/v1/auth/login', { method: 'POST', body: { email, password } })
      onSuccess(result.access_token)
    } catch (failure) {
      setError(failure.message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="portal-modal-overlay" onMouseDown={(event) => { if (event.target === event.currentTarget) onClose() }}>
      <section className="portal-modal" role="dialog" aria-modal="true" aria-label="Account access">
        <button className="portal-close" onClick={onClose} aria-label="Close">×</button>
        <h2>{mode === 'register' ? 'Create your account' : 'Welcome back'}</h2>
        <p>Save cultural crafts and contribute your own stories.</p>
        <form onSubmit={submit} className="portal-form">
          {mode === 'register' && <label>Username<input required minLength={3} maxLength={30} value={username} onChange={(event) => setUsername(event.target.value)} /></label>}
          <label>Email<input type="email" required value={email} onChange={(event) => setEmail(event.target.value)} /></label>
          <label>Password<input type="password" required minLength={8} value={password} onChange={(event) => setPassword(event.target.value)} /></label>
          {error && <p role="alert" className="portal-error">{error}</p>}
          <button className="portal-primary" type="submit" disabled={busy}>{busy ? 'Please wait…' : mode === 'register' ? 'Create account' : 'Log in'}</button>
        </form>
        <button className="portal-text-button" onClick={() => { setMode(mode === 'login' ? 'register' : 'login'); setError('') }}>
          {mode === 'login' ? 'New here? Create an account' : 'Already have an account? Log in'}
        </button>
      </section>
    </div>
  )
}
