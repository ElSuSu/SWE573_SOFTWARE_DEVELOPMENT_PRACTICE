import { useEffect, useState } from 'react'
import { api } from './api'

export default function CraftContributions({ craftId, token, user, onLogin }) {
  const endpoint = '/api/v1/products/' + craftId + '/contributions'
  const [page, setPage] = useState(null)
  const [revision, refresh] = useState(0)
  const [editor, setEditor] = useState(null)
  const [report, setReport] = useState(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(true)
  const [busy, setBusy] = useState(false)

  useEffect(() => {
    let current = true
    setLoading(true)
    api(endpoint).then((result) => {
      if (current) setPage(result)
    }).catch((failure) => {
      if (current) setError(failure.message)
    }).finally(() => {
      if (current) setLoading(false)
    })
    return () => { current = false }
  }, [endpoint, revision])

  useEffect(() => {
    setEditor(null)
    setReport(null)
  }, [user?.id])

  async function perform(action, onSuccess) {
    setBusy(true)
    setError('')
    try {
      onSuccess(await action())
    } catch (failure) {
      setError(failure.message)
    } finally {
      setBusy(false)
    }
  }

  function save(event) {
    event.preventDefault()
    const { id, kind, body } = editor
    perform(() => api(id ? endpoint + '/' + id : endpoint, {
      method: id ? 'PUT' : 'POST', token, body: { kind, body: body.trim() },
    }), () => {
      setEditor(null)
      refresh((value) => value + 1)
    })
  }

  return <section className="portal-related" aria-label="Community contributions">
    <h2>Community contributions</h2>
    {user ? <div className="portal-actions">
      <button type="button" className="portal-outline" disabled={busy} onClick={() => setEditor({ kind: 'comment', body: '' })}>Add comment</button>
      <button type="button" className="portal-outline" disabled={busy} onClick={() => setEditor({ kind: 'story', body: '' })}>Share a story</button>
    </div> : <button type="button" className="portal-outline" onClick={onLogin}>Log in to contribute</button>}
    {editor && <form onSubmit={save}>
      <label>
        {editor.kind === 'comment' ? 'Comment' : 'Your story or connection to this craft'}
        <textarea rows={editor.kind === 'story' ? 6 : 3} style={{ display: 'block', width: '100%' }}
          required maxLength={editor.kind === 'comment' ? 1000 : 5000} value={editor.body}
          onChange={(event) => setEditor({ ...editor, body: event.target.value })} />
      </label>
      <div className="portal-actions">
        <button type="submit" className="portal-outline" disabled={busy || !editor.body.trim()}>{editor.id ? 'Save changes' : 'Post'}</button>
        <button type="button" className="portal-text-button" disabled={busy} onClick={() => setEditor(null)}>Cancel</button>
      </div>
    </form>}
    {error && <p role="alert">{error}</p>}
    {loading && <p role="status">Loading contributions…</p>}
    {!loading && page?.items.length === 0 && <p>No contributions yet.</p>}
    {page?.items.map((item) => <article key={item.id} style={{ minWidth: 0 }}>
      <h3>{item.kind === 'story' ? 'Story' : 'Comment'} · {item.username}</h3>
      <p style={{ whiteSpace: 'pre-wrap', overflowWrap: 'anywhere' }}>{item.body}</p>
      {user?.id === item.author_id ? <div className="portal-actions">
        <button type="button" className="portal-text-button" disabled={busy} onClick={() => setEditor(item)}>Edit {item.kind}</button>
        <button type="button" className="portal-text-button" disabled={busy} onClick={() => {
          if (window.confirm('Remove this ' + item.kind + '?')) {
            perform(() => api(endpoint + '/' + item.id, { method: 'DELETE', token }), () => {
              setEditor(null)
              refresh((value) => value + 1)
            })
          }
        }}>Remove {item.kind}</button>
      </div> : user && <button type="button" className="portal-text-button" disabled={busy}
        onClick={() => setReport({ id: item.id, reason: '' })}>Report {item.kind}</button>}
      {report?.id === item.id && <form onSubmit={(event) => {
        event.preventDefault()
        perform(() => api('/api/v1/moderation/reports', {
          method: 'POST', token, body: { subject_type: 'contribution', subject_id: item.id, reason: report.reason.trim() },
        }), () => setReport({ id: item.id, sent: true }))
      }}>
        {report.sent ? <p role="status">Report submitted.</p> : <>
          <label>Reason <input value={report.reason} required minLength={5} maxLength={1000}
            onChange={(event) => setReport({ id: item.id, reason: event.target.value })} /></label>
          <button type="submit" className="portal-outline" disabled={busy || report.reason.trim().length < 5}>Send report</button>
          <button type="button" className="portal-text-button" disabled={busy} onClick={() => setReport(null)}>Cancel</button>
        </>}
      </form>}
    </article>)}
    {page?.next_before && <button type="button" className="portal-outline" disabled={busy || loading}
      onClick={() => perform(() => api(endpoint + '?before=' + page.next_before), (next) => {
        setPage({ items: [...page.items, ...next.items], next_before: next.next_before })
      })}>Load older contributions</button>}
  </section>
}
