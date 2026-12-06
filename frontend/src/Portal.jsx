import { DescriptionDetails, OtherDetails } from './CraftDescription'
import CraftMap from './CraftMap'
import PhotoViewer, { PhotoCredit, usePhotoSwipe } from './PhotoViewer'
import { useEffect, useRef, useState } from 'react'
import { api, mediaUrl } from './api'
import CraftContributions from './CraftContributions'
import AuthPanel from './AuthPanel'
import FollowButton from './FollowButton'
import CraftForm from './CraftForm'
import ModerationPanel from './ModerationPanel'
import './App.css'
import './Portal.css'

const emptyFilters = { q: '', product_type: '', location: '', photographed_at: '', photo_pin: '', material: '', technique: '', category: '', tag: '', color: '', year_from: '', year_to: '', sort: 'relevance' }

function Avatar({ person }) {
  const [failed, setFailed] = useState(false)
  return person.avatar_url && !failed
    ? <img className="portal-avatar" src={mediaUrl(person.avatar_url)} alt="" onError={() => setFailed(true)} />
    : <span className="portal-avatar-fallback" aria-hidden="true">{person.username.slice(0, 1).toUpperCase()}</span>
}

function CraftCard({ craft, onClick }) {
  return <button type="button" className="portal-card" onClick={onClick}>
    {craft.images?.[0] ? <img loading="lazy" src={mediaUrl(craft.images[0].image_url)} alt={craft.name} /> : <div className="portal-no-photo">No photograph</div>}
    <div className="portal-card-info"><strong>{craft.name}</strong><small>{craft.product_type} · {craft.location?.place_name}</small></div>
  </button>
}

const storyBasisLabels = {
  firsthand: 'Firsthand recollection or observation',
  attributed: 'Attributed account',
  fictional: 'Fictional or imagined story',
}

const storyRelationshipLabels = {
  personal: 'Personal', family: 'Family', community: 'Community', observed: 'Observed',
}

function CraftDetail({ craft, related, onMoreRelated, saved, onBookmark, onBack, onOpen, onProfile, onReport, onHide, hiding, token, user, onLogin }) {
  const [active, setActive] = useState(0)
  const [lightbox, setLightbox] = useState(false)
  const [storyExpanded, setStoryExpanded] = useState(false)
  const images = craft.images || []
  const image = images[active]
  const picture = image ? mediaUrl(image.image_url) : ''
  function change(delta) { setActive((i) => (i + delta + images.length) % images.length) }
  const swipe = usePhotoSwipe(change, images.length > 1)
  const story = craft.cultural_story || ''
  const storyCut = story.lastIndexOf(' ', 320)
  const storyCanExpand = story.length > 360
  const subtypeName = craft.description?.other_details?.Subtype || craft.subtype
  const storyPreview = story.slice(0, storyCut > 200 ? storyCut : 320)
  useEffect(() => { setActive(0); setLightbox(false); setStoryExpanded(false) }, [craft.id])
  return <main className="portal-page portal-detail">
    <div className="portal-section-head"><button type="button" className="portal-text-button" onClick={onBack}>← Back to Explore</button><span className="portal-eyebrow">{craft.description?.custom_category || craft.product_type}</span></div>
    <div className="portal-detail-grid">
      <section className="craft-detail-gallery" aria-label="Craft photographs">
        {picture ? <button className="photo-open" type="button" aria-label="Enlarge photo" {...swipe} onClick={() => setLightbox(true)}><img className="portal-detail-photo" src={picture} alt={image.caption || craft.name} /></button> : <p>No image provided</p>}
        <div className="portal-thumbnails">{images.map((item, i) => <button type="button" className={active === i ? 'active' : ''} aria-pressed={active === i} key={item.image_url} onClick={() => setActive(i)}><img src={mediaUrl(item.image_url)} alt={'Photo ' + (i + 1)} /></button>)}</div>
        {images.length > 1 && <div className="portal-actions"><button type="button" className="portal-outline" onClick={() => change(-1)}>← Previous</button><span>{active + 1} / {images.length}</span><button type="button" className="portal-outline" onClick={() => change(1)}>Next →</button></div>}
        <PhotoCredit photo={image} />
      </section>
      <section className="craft-detail-intro">
        <h1>{craft.name}</h1>{craft.production_year != null && <p>Production year: {craft.production_year}{craft.production_year_end != null && '–' + craft.production_year_end}</p>}{subtypeName && <p className="portal-muted">{subtypeName}</p>}<p>📍 {craft.location?.place_name || 'Location unavailable'}</p>
        {craft.author && <button className="portal-text-button portal-author" onClick={() => onProfile(craft.author.id)}><Avatar key={craft.author.avatar_url} person={craft.author} />By @{craft.author.username} · View profile</button>}
        <div className="portal-actions"><button type="button" className="portal-outline" onClick={onBookmark}>{saved ? '♥ Saved' : '♡ Save Craft'}</button><button type="button" className="portal-outline" onClick={() => navigator.clipboard.writeText(window.location.origin + '/?product=' + craft.id).catch(() => window.prompt('Copy link:', window.location.origin + '/?product=' + craft.id))}>Copy Link</button><button type="button" className="portal-outline" onClick={onReport}>Report</button>{user?.is_admin && <button type="button" className="portal-danger" disabled={hiding} onClick={onHide}>Hide craft</button>}</div>
        {story && <section className="craft-detail-story" aria-labelledby="craft-story-heading">
          <h2 id="craft-story-heading">Cultural Story</h2>
          {storyBasisLabels[craft.description?.story_basis] &&
            <p><strong>{storyBasisLabels[craft.description.story_basis]}</strong></p>}
          {storyRelationshipLabels[craft.description?.story_relationship] &&
            <p className="portal-muted">Contributor connection: {storyRelationshipLabels[craft.description.story_relationship]}</p>}
          <p id="craft-story-text">{storyCanExpand && !storyExpanded ? storyPreview + '…' : story}</p>
          {storyCanExpand && <button type="button" className="portal-text-button" aria-expanded={storyExpanded}
            aria-controls="craft-story-text" onClick={() => setStoryExpanded(!storyExpanded)}>
            {storyExpanded ? 'Read less' : 'Read full story'}
          </button>}
        </section>}
      </section>
    </div>
    <section className="craft-detail-record" aria-labelledby="craft-record-heading">
      <h2 id="craft-record-heading">Craft details</h2>
      <details className="craft-detail-group" open>
        <summary>Overview</summary>
        <div className="craft-detail-group-body">
        {craft.description_mode === 'parts' && <OtherDetails value={craft.description} />}
        {craft.description_mode === 'parts' && craft.description?.colors?.length > 0 &&
          <p><strong>Colors:</strong> {craft.description.colors.join(', ')}</p>}
        {craft.description_mode !== 'parts' && <>
          {[['Materials', craft.materials], ['Techniques', craft.techniques], ['Production Process', craft.production_process]].filter(([, values]) => values?.length).map(([title, values]) => <div className="portal-attribute" key={title}><h3>{title}</h3><div className="portal-tags">{(values || []).map((v) => <span key={v}>{v}</span>)}</div></div>)}
          {(craft.attributes || []).some((item) => item.attribute !== 'Subtype') && <div className="portal-attribute"><h3>Other Attributes</h3><div className="portal-tags">{craft.attributes.filter((item) => item.attribute !== 'Subtype').map((item, i) => <span key={i}>{item.attribute}: {item.value}</span>)}</div></div>}
          <DescriptionDetails value={craft.description} />
        </>}
        {craft.description?.tags?.length > 0 && <div className="portal-attribute">
          <h3>Tags</h3>
          <div className="portal-tags">{craft.description.tags.map((tag) => <span key={tag}>{tag}</span>)}</div>
        </div>}
        </div>
      </details>

        {craft.parts?.length > 0 && <details className="craft-detail-group">
          <summary>Parts ({craft.parts.length})</summary>
          <div className="craft-detail-group-body">
          {craft.parts.map((part) => <details className="craft-part" key={part.name}>
            <summary>{part.name}</summary>
            <div className="craft-section-fields">
            <DescriptionDetails value={part.description} />
            {[['Materials', part.materials], ['Techniques', part.techniques], ['Production Process', part.production_process]]
              .filter(([, entries]) => entries.length > 0)
              .map(([label, entries]) => <p key={label}><strong>{label}:</strong> {entries.join(', ')}</p>)}
            {part.attributes.map(({ attribute, value }) => <p key={attribute + ':' + value}><strong>{attribute}:</strong> {value}</p>)}
            </div>
          </details>)}
          </div>
        </details>}
      {(craft.photographed_at || craft.photo_latitude != null || craft.location?.latitude != null) && <details className="craft-detail-group">
        <summary>Locations</summary>
        <div className="craft-detail-group-body">
          {craft.photographed_at && <p><strong>Photographed at:</strong> {craft.photographed_at}</p>}
          {craft.location?.place_name && <p><strong>Cultural origin:</strong> {craft.location.place_name}</p>}
        <CraftMap title="Photographed location" latitude={craft.photo_latitude} longitude={craft.photo_longitude} />
        <CraftMap title="Cultural origin" latitude={craft.location?.latitude} longitude={craft.location?.longitude} />
        </div>
      </details>}
    </section>
    {craft.description?.production_steps?.length > 0 && <section className="portal-related" aria-labelledby="production-steps-heading">
      <h2 id="production-steps-heading">Production steps</h2>
      <ol>
        {craft.description.production_steps.map((step, index) => <li key={index} style={{ overflowWrap: 'anywhere' }}>
          <h3>{step.title}</h3>
          <p style={{ whiteSpace: 'pre-wrap' }}>{step.explanation}</p>
        </li>)}
      </ol>
    </section>}
    <CraftContributions key={craft.id} craftId={craft.id} token={token} user={user} onLogin={onLogin} />
    {related.length > 0 && <section className="portal-related"><h2>Related Crafts</h2><div className="portal-gallery">{related.slice(0, 6).map((item) => <CraftCard key={item.id} craft={item} onClick={() => onOpen(item)} />)}</div>
      {related.length > 6 && <button type="button" className="portal-outline" onClick={() => onMoreRelated(craft.product_type)}>View More</button>}
    </section>}
    {lightbox && picture && <PhotoViewer images={images} index={active} onIndex={setActive} onClose={() => setLightbox(false)} />}
  </main>
}

export default function Portal() {
  const [token, setToken] = useState(() => sessionStorage.getItem('indigenouscraft_token') || '')
  const [user, setUser] = useState(null)
  const [authMode, setAuthMode] = useState('login')
  const [showAuth, setShowAuth] = useState(() => Boolean(new URLSearchParams(window.location.search).get('reset')))
  const [screen, setScreen] = useState('explore')
  const [colors, setColors] = useState([])
  const [types, setTypes] = useState([])
  const [filters, setFilters] = useState(emptyFilters)
  const [exploreSeed] = useState(() => Math.floor(Math.random() * 2147483647))
  const [advanced, setAdvanced] = useState(false)
  const [results, setResults] = useState([])
  const [loading, setLoading] = useState(true)
  const [hasMore, setHasMore] = useState(false)
  const [offset, setOffset] = useState(0)
  const [selected, setSelected] = useState(null)
  const [hidingCraft, setHidingCraft] = useState(false)
  const [related, setRelated] = useState([])
  const [publicProfile, setPublicProfile] = useState(null)
  const [profileBio, setProfileBio] = useState('')
  const [profileAvatar, setProfileAvatar] = useState('')
  const [profilePhoto, setProfilePhoto] = useState(null)
  const [editingProfile, setEditingProfile] = useState(false)
  const [savingProfile, setSavingProfile] = useState(false)
  const [myProducts, setMyProducts] = useState([])
  const [myTab, setMyTab] = useState('published')
  const [savedProducts, setSavedProducts] = useState([])
  const [pendingBookmark, setPendingBookmark] = useState(null)
  const [editing, setEditing] = useState(null)
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')
  const [revision, setRevision] = useState(0)
  const sentinel = useRef(null)

  useEffect(() => {
    api('/api/v1/product-types').then(setTypes).catch((e) => setError(e.message))
    api('/api/v1/catalog-colors').then(setColors).catch((e) => setError(e.message))
  }, [])
  useEffect(() => {
    if (!token) { setUser(null); setSavedProducts([]); return }
    api('/api/v1/auth/me', { token }).then(setUser).catch(() => { sessionStorage.removeItem('indigenouscraft_token'); setToken('') })
    api('/api/v1/users/me/bookmarks', { token }).then(setSavedProducts).catch(() => setSavedProducts([]))
  }, [token, revision])

  useEffect(() => {
    if (screen !== 'explore') return
    setLoading(true)
    setHasMore(false)
    const controller = new AbortController()
    const timer = window.setTimeout(() => {
      const query = new URLSearchParams()
      Object.entries(filters).forEach(([name, value]) => { if (value) query.set(name, value) })
      if (filters.sort === 'relevance' && Object.entries(filters).every(([name, value]) => name === 'sort' || !value)) {
        query.set('sort', 'explore')
        query.set('seed', String(exploreSeed))
      }
      query.set('limit', '20'); query.set('offset', String(offset))
      if (offset === 0) setLoading(true)
      api('/api/v1/products?' + query.toString(), { signal: controller.signal }).then((items) => {
        setResults((prior) => offset === 0 ? items : [...prior, ...items.filter((item) => !prior.some((p) => p.id === item.id))])
        setHasMore(items.length === 20)
        setError('')
      }).catch((e) => { if (e.name !== 'AbortError') setError('Cannot connect to Python API. Start FastAPI on port 8000. ' + e.message) }).finally(() => setLoading(false))
    }, 200)
    return () => { window.clearTimeout(timer); controller.abort() }
  }, [screen, filters, offset, revision])

  useEffect(() => {
    if (screen !== 'explore' || !hasMore || loading || !sentinel.current) return
    const observer = new IntersectionObserver((entries) => { if (entries[0]?.isIntersecting) setOffset((x) => x + 20) })
    observer.observe(sentinel.current)
    return () => observer.disconnect()
  }, [screen, hasMore, loading, results.length])

  useEffect(() => {
    const id = new URLSearchParams(window.location.search).get('product')
    if (id && /^\d+$/.test(id)) api('/api/v1/products/' + id).then(openProduct).catch(() => {})
  }, [])

  useEffect(() => {
    if (!token || (screen !== 'my' && screen !== 'saved')) return
    const route = screen === 'my' ? '/api/v1/users/me/products' : '/api/v1/users/me/bookmarks'
    api(route, { token }).then(screen === 'my' ? setMyProducts : setSavedProducts).catch((e) => setError(e.message))
  }, [screen, token, revision])

  function setFilter(name, value) { setFilters((before) => ({ ...before, [name]: value })); setOffset(0) }
  function navigate(target, force = false) {
    if (!force && document.querySelector('main[data-unsaved="true"]') &&
        !window.confirm('Discard unsaved changes?')) return false
    if (target !== 'detail') window.history.replaceState({}, '', '/')
    setScreen(target); setMessage(''); setError('')
    window.scrollTo(0, 0)
    return true
  }
  async function openProduct(product) {
    setSelected(product); navigate('detail'); setRelated([])
    const detail = await api('/api/v1/products/' + product.id).catch(() => product)
    setSelected(detail)
    api('/api/v1/products/' + product.id + '/related?limit=7').then(setRelated).catch(() => setRelated([]))
    window.history.replaceState({}, '', '/?product=' + product.id)
  }
  function exploreRelated(productType) {
    setFilters({ ...emptyFilters, product_type: productType })
    setOffset(0)
    navigate('explore')
  }
  function backToExplore() { window.history.replaceState({}, '', '/'); navigate('explore') }
  async function openProfile(id) {
    try {
      const profile = await api('/api/v1/users/' + id)
      setPublicProfile(profile)
      setEditingProfile(false)
      navigate('profile')
    } catch (e) { setError(e.message) }
  }
  function editProfile() {
    setProfileBio(publicProfile.bio || '')
    setProfileAvatar(publicProfile.avatar_url || '')
    setProfilePhoto(null)
    setEditingProfile(true)
  }

  async function saveProfile(event) {
    event.preventDefault()
    if (!token || savingProfile) return
    setSavingProfile(true)
    setError('')
    try {
      let avatarUrl = profileAvatar
      if (profilePhoto) {
        const form = new FormData()
        form.append('file', profilePhoto)
        const uploaded = await api('/api/v1/images', { method: 'POST', token, body: form })
        avatarUrl = uploaded.image_url
        setProfileAvatar(avatarUrl)
        setProfilePhoto(null)
      }
      const updated = await api('/api/v1/users/me', { method: 'PATCH', token, body: { bio: profileBio, avatar_url: avatarUrl || null } })
      setPublicProfile((previous) => previous?.id === updated.id ? { ...previous, bio: updated.bio, avatar_url: updated.avatar_url } : previous)
      setEditingProfile(false)
      setMessage('Profile updated')
    } catch (e) { setError(e.message) }
    finally { setSavingProfile(false) }
  }
  async function loggedIn(newToken) {
    sessionStorage.setItem('indigenouscraft_token', newToken)
    setToken(newToken)
    setShowAuth(false)
    if (pendingBookmark) {
      try { await api('/api/v1/users/me/bookmarks/' + pendingBookmark, { method: 'POST', token: newToken }) }
      catch (e) { setError(e.message) }
      setPendingBookmark(null)
    }
    setRevision((i) => i + 1)
  }
  async function logout() {
    if (document.querySelector('main[data-unsaved="true"]') &&
        !window.confirm('Discard unsaved changes and log out?')) return
    try { await api('/api/v1/auth/logout', { method: 'POST', token }) }
    catch { /* clear local session anyway */ }
    sessionStorage.removeItem('indigenouscraft_token')
    setToken('')
    navigate('explore', true)
  }
  function requireLogin(next) { if (!token) { setShowAuth(true); return } next() }
  async function hideCraft() {
    if (hidingCraft || !selected || !user?.is_admin) return
    if (!window.confirm('Hide “' + selected.name + '” from the public catalog?')) return
    setHidingCraft(true)
    setError('')
    try {
      await api('/api/v1/moderation/products/' + selected.id + '/hide', { method: 'POST', token })
      backToExplore()
      setRevision((current) => current + 1)
      setMessage('Craft hidden from the public catalog.')
    } catch (failure) {
      setError(failure.message)
    } finally {
      setHidingCraft(false)
    }
  }

  async function reportProduct() {
    if (!token) { setShowAuth(true); return }
    if (user?.id === selected.author?.id) { setError('You cannot report your own craft.'); return }
    const reason = window.prompt('Why are you reporting this craft?')
    if (!reason) return
    try {
      await api('/api/v1/moderation/reports', {
        method: 'POST', token,
        body: { subject_type: 'product', subject_id: selected.id, reason },
      })
      setMessage('Thank you. Your report was submitted for review.')
    } catch (failure) { setError(failure.message) }
  }
  async function toggleBookmark() {
    if (!token) { setPendingBookmark(selected.id); setShowAuth(true); return }
    const exists = savedProducts.some((item) => item.id === selected.id)
    try {
      await api('/api/v1/users/me/bookmarks/' + selected.id, { method: exists ? 'DELETE' : 'POST', token })
      const updated = await api('/api/v1/users/me/bookmarks', { token })
      setSavedProducts(updated)
    } catch (e) { setError(e.message) }
  }
  async function deleteMine(id) {
    if (!window.confirm('Delete this craft? It will disappear from public and personal listings.')) return
    try { await api('/api/v1/users/me/products/' + id, { method: 'DELETE', token }); setRevision((i) => i + 1) }
    catch (e) { setError(e.message) }
  }

  const featuredPhoto = results.find((craft) => craft.images?.[0])?.images[0]
  return <div className="app">
    <header className="navbar"><button type="button" className="brand portal-brand-button" onClick={backToExplore}>IndigenousCraft</button>
      <nav className="portal-nav-actions"><button onClick={backToExplore}>Explore</button>{user && <><button onClick={() => navigate('my')}>My Products</button><button onClick={() => navigate('saved')}>Saved Crafts</button><button onClick={() => openProfile(user.id)}>My Profile</button>{user.is_admin && <button onClick={() => navigate('admin')}>Admin</button>}<button onClick={() => { setEditing(null); navigate('add') }}>+ Add Craft</button></>}
        {user ? <><span>Hi, {user.username}</span><button onClick={logout}>Log out</button></> : <><button onClick={() => { setAuthMode('login'); setShowAuth(true) }}>Log in</button><button className="signup-button" onClick={() => { setAuthMode('register'); setShowAuth(true) }}>Register</button></>}</nav></header>
    {error && <p role="alert" className="portal-error portal-banner">{error}</p>}
    {message && <p role="status" className="portal-banner">{message}</p>}
    {screen === 'explore' && <main className="collection-main"><section className="hero collection-hero">
      <div className="collection-intro">
        <h1>Discover Crafts Around the World</h1>
        <p className="hero-description">Explore the objects people make, the places they come from, and the skills behind them.</p>
        <a className="collection-link" href="#craft-catalog">Browse the collection</a>
      </div>
      <div className="collection-hero-image">
        {featuredPhoto && <img alt="" src={mediaUrl(featuredPhoto.image_url)} />}
      </div>
    </section>
      <section id="craft-catalog" className="explore-section"><div className="search-area"><div className="search-row"><input type="search" placeholder="Search crafts, materials, locations..." value={filters.q} onChange={(e) => setFilter('q', e.target.value)} /><button className="advanced-button" onClick={() => setAdvanced((v) => !v)}>Advanced Search</button></div>
        <div className="portal-catalog-type"><label>Product Type<select value={filters.product_type} onChange={(e) => setFilter('product_type', e.target.value)}><option value="">All</option>{types.map((t) => <option key={t.id} value={t.name}>{t.label || t.name}</option>)}</select></label></div>
        <nav className="craft-family-strip" aria-label="Craft categories">
          {['', ...new Set(types.map((type) => type.category).filter(Boolean))].map((category) =>
            <button key={category} type="button" aria-pressed={filters.category === category}
              onClick={() => { setFilters((previous) => ({ ...previous, category, product_type: '' })); setOffset(0) }}>{category || 'All categories'}</button>)}
        </nav>
        {advanced && <div className="advanced-panel">
          <label>Tag<input maxLength={40} value={filters.tag} onChange={(e) => setFilter('tag', e.target.value)} placeholder="e.g. family keepsake" /></label>
          <label>Cultural origin<input value={filters.location} onChange={(e) => setFilter('location', e.target.value)} placeholder="Region or country" /></label>
          <label>Photographed at<input value={filters.photographed_at} maxLength={200}
            onChange={(e) => setFilter('photographed_at', e.target.value)} placeholder="City, region or country" /></label>
          <label>Photo map pin<select value={filters.photo_pin} onChange={(e) => setFilter('photo_pin', e.target.value)}>
            <option value="">Any</option>
            <option value="with_pin">With a saved pin</option>
            <option value="without_pin">Named place without a pin</option>
          </select></label>
          <label>Material<input value={filters.material} onChange={(e) => setFilter('material', e.target.value)} placeholder="e.g. Wool" /></label>
          <label>Technique<input value={filters.technique} onChange={(e) => setFilter('technique', e.target.value)} placeholder="e.g. Weaving" /></label>
          <label>Color<select value={filters.color} onChange={(e) => setFilter('color', e.target.value)}>
            <option value="">Any color</option>{colors.map((color) => <option key={color}>{color}</option>)}
          </select></label>
          <label>From year<input type="number" value={filters.year_from} onChange={(e) => setFilter('year_from', e.target.value)} /></label>
          <label>To year<input type="number" value={filters.year_to} onChange={(e) => setFilter('year_to', e.target.value)} /></label>
          <label>Sort By<select value={filters.sort} onChange={(e) => setFilter('sort', e.target.value)}><option value="relevance">Most Relevant</option><option value="newest">Newest First</option><option value="oldest">Oldest First</option></select></label>
          <button onClick={() => { setFilters(emptyFilters); setOffset(0) }}>Clear Filters</button></div>}</div>
        <div className="section-heading"><div><h2>Explore Crafts</h2><p>Published cultural craft records</p></div><span>{results.length} crafts loaded</span></div>
        {loading && results.length === 0 ? <p>Loading crafts…</p> : results.length ? <div className="portal-gallery">{results.map((craft) => <CraftCard key={craft.id} craft={craft} onClick={() => openProduct(craft)} />)}</div> : !error && <div className="portal-empty"><h3>No crafts match these filters</h3><p>Clear a filter or browse all categories.</p><button className="portal-primary" onClick={() => requireLogin(() => { setEditing(null); navigate('add') })}>Add Craft</button></div>}
        {hasMore && <div ref={sentinel} className="portal-pagination">{loading ? 'Loading more…' : <button className="portal-outline" onClick={() => setOffset((n) => n + 20)}>Load More</button>}</div>}
      </section></main>}
    {screen === 'detail' && selected && <CraftDetail craft={selected} related={related} onMoreRelated={exploreRelated} saved={savedProducts.some((p) => p.id === selected.id)} onBookmark={toggleBookmark} onBack={backToExplore} onOpen={openProduct} onProfile={openProfile} onReport={reportProduct} onHide={hideCraft} hiding={hidingCraft} token={token} user={user} onLogin={() => { setAuthMode('login'); setShowAuth(true) }} />}
    {(screen === 'add' || screen === 'edit') && token && <CraftForm key={editing?.id || 'new'} token={token} types={types} initial={editing} onTypeAdded={(type) => setTypes((prior) => prior.some((item) => item.id === type.id) ? prior : [...prior, type])} onSave={(status) => { setMyTab(status); setRevision((i) => i + 1); navigate('my', true); setMessage('Craft saved successfully') }} onCancel={() => navigate('my', true)} />}
    {screen === 'my' && <main className="portal-page"><div className="portal-section-head"><h1>My Products</h1><button className="portal-primary" onClick={() => { setEditing(null); navigate('add') }}>+ Add Craft</button></div><div className="portal-tabs">{['published', 'draft'].map((name) => <button key={name} className={name === myTab ? 'active' : ''} onClick={() => setMyTab(name)}>{name === 'draft' ? 'Drafts' : 'Published'}</button>)}</div>
      <div className="portal-list">{myProducts.filter((p) => p.status === myTab).map((item) => <div className="portal-list-item" key={item.id}>{item.images?.[0] && <img src={mediaUrl(item.images[0].image_url)} alt={item.name} />}<div><strong>{item.name || 'Untitled draft'}</strong><p>{item.product_type} · {item.status}</p></div><button className="portal-outline" onClick={() => { setEditing(item); navigate('edit') }}>Edit</button>{item.status === 'published' && <button className="portal-outline" onClick={() => openProduct(item)}>View</button>}<button className="portal-outline" onClick={() => deleteMine(item.id)}>Delete</button></div>)}{myProducts.filter((p) => p.status === myTab).length === 0 && <p>No {myTab} crafts yet.</p>}</div></main>}
    {screen === 'saved' && <main className="portal-page"><h1>Saved Crafts</h1>{savedProducts.length ? <div className="portal-gallery">{savedProducts.map((item) => <CraftCard key={item.id} craft={item} onClick={() => openProduct(item)} />)}</div> : <p>You have not saved any crafts yet.</p>}</main>}
    {screen === 'admin' && user?.is_admin && <ModerationPanel token={token} onBack={backToExplore} />}
    {screen === 'profile' && publicProfile && <main className="portal-page">
      <div className="portal-profile-header">
        <Avatar key={publicProfile.avatar_url} person={publicProfile} />
        <div className="portal-profile-identity">
          <h1>@{publicProfile.username}</h1>
          {publicProfile.bio && <p>{publicProfile.bio}</p>}
        </div>
        {(!token || (user && user.id !== publicProfile.id)) && <FollowButton
          key={publicProfile.id + ':' + Boolean(token)} profileId={publicProfile.id} token={token}
          onLogin={() => { setAuthMode('login'); setShowAuth(true) }} />}
        {user?.id === publicProfile.id && <button type="button" className="portal-outline"
          aria-expanded={editingProfile} onClick={editProfile} disabled={editingProfile}>Edit profile</button>}
      </div>
      {user?.id === publicProfile.id && editingProfile && <form className="portal-panel portal-form" onSubmit={saveProfile}>
        <h2>Edit My Profile</h2>
        <label>Profile photo<input type="file" accept="image/jpeg,image/png,image/webp,image/heic,image/heif,.heic,.heif"
          disabled={savingProfile} onChange={(event) => setProfilePhoto(event.target.files[0] || null)} /></label>
        {(profileAvatar || profilePhoto) && <button type="button" className="portal-text-button" disabled={savingProfile}
          onClick={(event) => {
            event.currentTarget.form.querySelector('input[type="file"]').value = ''
            setProfilePhoto(null)
            setProfileAvatar('')
          }}>Remove photo</button>}
        <label>Bio<textarea rows={3} maxLength={300} value={profileBio} disabled={savingProfile}
          onChange={(event) => setProfileBio(event.target.value)} /></label>
        <div className="portal-actions">
          <button className="portal-primary" disabled={savingProfile}>{savingProfile ? 'Saving…' : 'Save Profile'}</button>
          <button type="button" className="portal-outline" disabled={savingProfile}
            onClick={() => setEditingProfile(false)}>Cancel</button>
        </div>
      </form>}
      <h2>Published Crafts</h2>{publicProfile.products?.length ? <div className="portal-gallery">{publicProfile.products.map((craft) => <CraftCard key={craft.id} craft={craft} onClick={() => openProduct(craft)} />)}</div> : <p>No published crafts yet.</p>}
    </main>}
    {showAuth && <AuthPanel initialMode={authMode} onSuccess={loggedIn} onClose={() => setShowAuth(false)} />}
  </div>
}
