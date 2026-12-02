import { useEffect, useRef, useState } from 'react'
import { api } from './api'

export default function AuthPanel({ onSuccess, onClose, initialMode = 'login' }) {
  const resetToken = new URLSearchParams(window.location.search).get('reset')
  const [mode, setMode] = useState(resetToken ? 'reset-confirm' : initialMode)
  const [username, setUsername] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')

  const dialog = useRef(null)
  useEffect(() => {
    const element = dialog.current
    element.showModal()
    return () => element.close()
  }, [])

  function dismiss() {
    dialog.current.close()
    onClose()
  }

  async function submit(event) {
    event.preventDefault()
    setError(''); setNotice(''); setBusy(true)
    try {
      if (mode === 'reset-request') {
        await api('/api/v1/auth/password-reset/request', { method: 'POST', body: { email } })
        setNotice('If an account exists, a password-reset message has been sent.')
      } else if (mode === 'reset-confirm') {
        await api('/api/v1/auth/password-reset/confirm', { method: 'POST', body: { token: resetToken, password } })
        window.history.replaceState({}, '', '/')
        setNotice('Password changed. You can log in.')
        setMode('login')
      } else {
        if (mode === 'register') {
          await api('/api/v1/auth/register', { method: 'POST', body: { username, email, password } })
        }
        const result = await api('/api/v1/auth/login', { method: 'POST', body: { email, password } })
        onSuccess(result.access_token)
      }
    } catch (failure) {
      setError(failure.message)
    } finally {
      setBusy(false)
    }
  }

  const heading = mode === 'register' ? 'Create your account' : mode.startsWith('reset') ? 'Reset your password' : 'Welcome back'
  return (
    <dialog ref={dialog} className="portal-modal-overlay" aria-label="Account access"
      onCancel={(event) => { event.preventDefault(); dismiss() }}
      onMouseDown={(event) => { if (event.target === event.currentTarget) dismiss() }}>
      <section className="portal-modal">
        <button type="button" className="portal-close" onClick={dismiss} aria-label="Close">×</button>
        <h2>{heading}</h2>
        <p>{mode.startsWith('reset') ? 'Use your account email or a reset link sent to you.' : 'Save cultural crafts and contribute your own stories.'}</p>
        <form onSubmit={submit} className="portal-form">
          {mode === 'register' && <label>Username<input required minLength={3} maxLength={30} pattern="[\p{L}\p{N}_]+" title="Use 3–30 letters, numbers or underscores. Turkish letters are welcome." value={username} onChange={(event) => setUsername(event.target.value)} /><small>3–30 letters, numbers or underscores. Turkish letters are welcome.</small></label>}
          {mode !== 'reset-confirm' && <label>Email<input type="email" required value={email} onChange={(event) => setEmail(event.target.value)} /></label>}
          {mode !== 'reset-request' && <label>{mode === 'reset-confirm' ? 'New password' : 'Password'}<input type="password" required minLength={8} value={password} onChange={(event) => setPassword(event.target.value)} /></label>}
          {error && <p role="alert" className="portal-error">{error}</p>}
          {notice && <p role="status">{notice}</p>}
          <button className="portal-primary" type="submit" disabled={busy}>{busy ? 'Please wait…' : mode === 'register' ? 'Create account' : mode === 'reset-request' ? 'Send reset link' : mode === 'reset-confirm' ? 'Set new password' : 'Log in'}</button>
        </form>
        {mode === 'login' && <button type="button" className="portal-text-button" onClick={() => { setMode('reset-request'); setError(''); setNotice('') }}>Forgot password?</button>}
        {mode !== 'reset-confirm' && <button type="button" className="portal-text-button" onClick={() => { setMode(mode === 'login' ? 'register' : 'login'); setError(''); setNotice('') }}>
          {mode === 'login' ? 'New here? Create an account' : 'Back to login'}
        </button>}
      </section>
    </dialog>
  )
}
