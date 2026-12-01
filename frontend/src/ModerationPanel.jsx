import { useEffect, useState } from 'react'
import { api } from './api'

export default function ModerationPanel({ token, onBack }) {
  const [summary, setSummary] = useState(null)
  const [reports,setReports] = useState([])
  const [status,setStatus] = useState('pending')
  const [error,setError] = useState('')
  const [notice,setNotice] = useState('')
  const [busy,setBusy] = useState(false)

  useEffect(() => {
    let active=true
    api('/api/v1/moderation/summary',{token}).then((data) => { if (active) setSummary(data) }).catch(() => {})
    api('/api/v1/moderation/reports?status='+status,{token})
      .then((items)=>{if(active)setReports(items)})
      .catch((failure)=>{if(active)setError(failure.message)})
    return ()=>{active=false}
  },[status,token])

  async function decide(report,action) {
    if (action==='hide' && !window.confirm(
      'Hide this item? Existing craft references will stay stored, but the reported content will no longer be available to new users.'
    )) return
    setBusy(true);setError('');setNotice('')
    try {
      await api('/api/v1/moderation/reports/'+report.id+'/resolve',{
        method:'POST',token,body:{action},
      })
      setSummary((previous) => previous && ({ ...previous, pending_reports: Math.max(0, previous.pending_reports - 1),
        published_crafts: Math.max(0, previous.published_crafts - Number(action === 'hide' && report.subject_type === 'product')) }))
      setReports((previous)=>previous.filter((item)=>item.id!==report.id))
      setNotice(action==='hide'?'Item hidden without deleting its historical references.':'Report dismissed.')
    } catch(failure){setError(failure.message)}
    finally{setBusy(false)}
  }

  return <main className="portal-page">
    <div className="portal-section-head"><div><p className="portal-eyebrow">BACK OFFICE</p>
      <h1>Moderation Reports</h1></div>
      <button type="button" className="portal-outline" onClick={onBack}>Back to Explore</button>
    </div>
    <p className="portal-muted">Only explicitly promoted administrators can review and resolve reports.</p>
    {summary && <p role="status">{summary.users} users · {summary.published_crafts} published crafts · {summary.pending_reports} pending reports</p>}
    <div className="portal-tabs">{['pending','dismissed','actioned'].map((choice)=>
      <button type="button" key={choice} className={status===choice?'active':''} onClick={()=>setStatus(choice)}>
        {choice[0].toUpperCase()+choice.slice(1)}
      </button>)}</div>
    {error && <p role="alert" className="portal-error">{error}</p>}
    {notice && <p role="status">{notice}</p>}
    <div className="portal-list">
      {reports.map((report)=><article className="portal-list-item" key={report.id}>
        <div><strong>#{report.id} · {report.subject_type} #{report.subject_id}</strong>
          <p>{report.reason}</p><small>{report.created_at}</small>
          {report.contribution_kind && <>
            <p><strong>Reported {report.contribution_kind}</strong></p>
            <p style={{ whiteSpace: 'pre-wrap', overflowWrap: 'anywhere' }}>{report.contribution_body}</p>
            <p><a href={'/?product=' + report.contribution_product_id} target="_blank" rel="noreferrer">Open associated craft</a></p>
          </>}
          {report.subject_type === 'product' && status !== 'actioned' && <p>
            <a href={'/?product=' + report.subject_id} target="_blank" rel="noreferrer">Open reported craft</a>
          </p>}</div>
        {status==='pending' && <>
          <button type="button" disabled={busy} className="portal-outline" onClick={()=>decide(report,'dismiss')}>Dismiss</button>
          <button type="button" disabled={busy} className="portal-primary" onClick={()=>decide(report,'hide')}>Hide content</button>
        </>}
      </article>)}
      {!reports.length && !error && <p>No {status} reports.</p>}
    </div>
  </main>
}
