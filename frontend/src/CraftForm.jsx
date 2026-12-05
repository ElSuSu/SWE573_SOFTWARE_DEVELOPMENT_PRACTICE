import { CatalogChoices, CustomMeasurements, DescriptionFields, MakingTools, isOtherOption, OtherDetailInput, withOtherDetail } from './CraftDescription'
import CraftMap from './CraftMap'
import PhotoViewer from './PhotoViewer'
import { useEffect, useRef, useState } from 'react'
import { api, mediaUrl } from './api'

async function prepareCameraJpeg(file) {
  if (file.size > 25 * 1024 * 1024 || !(/image\/jpe?g/i.test(file.type) || /\.jpe?g$/i.test(file.name))) return file
  const url = URL.createObjectURL(file)
  const image = new Image()
  try {
    image.src = url
    await image.decode()
    const longest = Math.max(image.naturalWidth, image.naturalHeight)
    if (longest <= 2560) return file
    const scale = 2560 / longest
    const canvas = document.createElement('canvas')
    canvas.width = Math.max(1, Math.round(image.naturalWidth * scale))
    canvas.height = Math.max(1, Math.round(image.naturalHeight * scale))
    try {
      canvas.getContext('2d').drawImage(image, 0, 0, canvas.width, canvas.height)
      const blob = await new Promise(resolve => canvas.toBlob(resolve, 'image/jpeg', 0.9))
      return blob ? new File([blob], file.name, { type: 'image/jpeg' }) : file
    } finally {
      canvas.width = canvas.height = 0
    }
  } catch {
    return file
  } finally {
    URL.revokeObjectURL(url)
  }
}

function ChoiceGroup({ title, kind, choices, selected, onChange, onAdd, busy, required = false }) {
  const [custom, setCustom] = useState('')
  const [adding, setAdding] = useState(false)
  const available = choices.filter((item) => item.kind === kind)
  async function add(event) {
    event.preventDefault()
    if (!custom.trim()) return
    if (!await onAdd(kind, custom.trim())) return
    setCustom('')
    setAdding(false)
  }
  return (
    <fieldset className="portal-fieldset">
      <legend>{title}{required ? ' *' : ''}</legend>
      <div className="portal-checks">
        {available.map((item) => (
          <label key={item.id} className="portal-check">
            <input type="checkbox" checked={selected.includes(item.id)}
              onChange={() => onChange(selected.includes(item.id) ? selected.filter((id) => id !== item.id) : [...selected, item.id])} />
            {item.label}
          </label>
        ))}
      </div>
      {onAdd && (!adding ? <button type="button" className="portal-text-button" onClick={() => setAdding(true)}>+ Other / Add New</button> : (
        <div className="portal-inline">
          <input aria-label={'New ' + kind} value={custom} disabled={busy} onChange={(event) => setCustom(event.target.value)} maxLength={80} placeholder={'New ' + kind} />
          <button type="button" disabled={busy || !custom.trim()} onClick={add}>Add</button>
          <button type="button" onClick={() => setAdding(false)}>Cancel</button>
        </div>
      ))}
    </fieldset>
  )
}

const isCustomSubtype = (label) => label === 'Unclassified object' || isOtherOption(label)
const unknownOrigin = 'Unknown / Unverified'
const selectionKeys = { material: 'material_ids', technique: 'technique_ids', process: 'production_process_ids' }
const blankPart = (name) => ({
  name, material_ids: [], technique_ids: [], production_process_ids: [], attribute_option_ids: [],
})
const toggle = (values, id) => values.includes(id) ? values.filter((item) => item !== id) : [...values, id]

const blank = () => ({
  name: '', product_type_id: 1, cultural_story: '',
  location: { place_name: '', latitude: '', longitude: '' },
  images: [], material_ids: [], technique_ids: [], production_process_ids: [],
  attribute_option_ids: [], parts: [], photographed_at: '', status: 'draft', cover_index: 0,
})

export default function CraftForm({ token, types, initial, onSave, onCancel, onTypeAdded }) {
  const [value, setValue] = useState(() => initial ? ({
    ...blank(), ...initial,
    product_type_id: initial.product_type_id || types.find((t) => t.name === initial.product_type)?.id || 1,
    cover_index: Math.max(0, initial.images?.findIndex((image) => image.is_cover) ?? 0),
  }) : blank())
  const [writeSubtype, setWriteSubtype] = useState(Boolean(initial?.description?.other_details?.Subtype))
  const [tagInput, setTagInput] = useState('')
  const [tagNotice, setTagNotice] = useState('')
  const tags = value.description?.tags || []
  const productionSteps = value.description?.production_steps || []
  const [family, setFamily] = useState('')
  const [addingType, setAddingType] = useState(false)
  const [newTypeName, setNewTypeName] = useState('')
  const [homeGroup, setHomeGroup] = useState('')
  const currentType = types.find((type) => type.id === value.product_type_id)
  const activeFamily = family || (currentType?.home_group ? 'Home and Living' : currentType?.category || '')
  const activeGroup = homeGroup || currentType?.home_group || ''
  const families = ['Home and Living', ...new Set(types.map((type) => type.category).filter((category) => category && category !== 'Home and Living'))]
  const homeGroups = [...new Set(types.map((type) => type.home_group).filter(Boolean))]
  const typeChoices = types.filter((type) => activeFamily === 'Home and Living'
    ? type.home_group === activeGroup : type.category === activeFamily)
  const curated = currentType?.home_group === 'Home Textiles' && !currentType.is_custom
  const [options, setOptions] = useState({ choices: [], attributes: [] })
  const [photoIndex, setPhotoIndex] = useState(null)
  const [descriptionMode, setDescriptionMode] = useState(() => initial?.description_mode || (initial?.parts?.length ? 'parts' : 'whole'))
  const [expandedPart, setExpandedPart] = useState(null)
  const [partName, setPartName] = useState('')
  const [customPart, setCustomPart] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [photoError, setPhotoError] = useState('')
  const [uploadingPhotos, setUploadingPhotos] = useState(false)
  const [notice, setNotice] = useState('')
  const [dirty, setDirty] = useState(false)
  const [query, setQuery] = useState('')
  const [placeResults, setPlaceResults] = useState([])
  const [lookupTarget, setLookupTarget] = useState('origin')
  const [searching, setSearching] = useState(false)
  const lastLookup = useRef(0)
  const [newAttribute, setNewAttribute] = useState('')
  const [attributeTarget, setAttributeTarget] = useState(undefined)

  useEffect(() => {
    let active = true
    api('/api/v1/product-types/' + value.product_type_id + '/options').then((data) => {
      if (active) setOptions(data)
    }).catch((failure) => { if (active) setError(failure.message) })
    return () => { active = false }
  }, [value.product_type_id])

  useEffect(() => {
    if (!dirty) return
    const warn = (event) => { event.preventDefault(); event.returnValue = '' }
    window.addEventListener('beforeunload', warn)
    return () => window.removeEventListener('beforeunload', warn)
  }, [dirty])

  function update(patch) {
    setValue((previous) => ({ ...previous, ...patch }))
    setDirty(true)
  }

  function updateTags(nextTags) {
    update({ description: { ...value.description, tags: nextTags } })
  }

  function addTag() {
    const tag = tagInput.trim().replace(/\s+/g, ' ').toLowerCase().replace(/i\u0307/g, 'i')
    if (!tag || tags.length >= 12) return
    if (tags.includes(tag)) {
      setTagNotice('This tag is already added.')
      return
    }
    updateTags([...tags, tag])
    setTagInput('')
    setTagNotice('')
  }

  function setType(id, confirmed = false) {
    if (Number(id) === value.product_type_id) return true
    if (!confirmed && value.parts.length && !window.confirm('Changing the product type clears the current parts and selections. Continue?')) return false
    setOptions({ choices: [], attributes: [] })
    setPartName('')
    setCustomPart('')
    setWriteSubtype(false)
    const otherDetails = Object.fromEntries(Object.entries(value.description?.other_details || {})
      .filter(([field]) => ['Colors', 'Surface texture', 'Tools'].includes(field)))
    update({ description: value.description && { ...value.description, other_details: otherDetails },
      product_type_id: Number(id), material_ids: [], technique_ids: [],
      production_process_ids: [], attribute_option_ids: [], parts: [] })
    return true
  }

  async function addProductType() {
    const name = newTypeName.trim()
    if (!name || !activeFamily) return
    if (value.parts.length && !window.confirm('Changing the product type clears the current parts and selections. Continue?')) return
    setBusy(true)
    setError('')
    try {
      const type = await api('/api/v1/product-types', {
        method: 'POST', token,
        body: { name, category: activeFamily, home_group: activeFamily === 'Home and Living' ? activeGroup : null },
      })
      onTypeAdded(type)
      setType(type.id, true)
      setNewTypeName('')
      setAddingType(false)
    } catch (failure) {
      setError(failure.message)
    } finally {
      setBusy(false)
    }
  }

  function updatePart(index, patch) {
    update({ parts: value.parts.map((part, i) => i === index ? { ...part, ...patch } : part) })
  }

  function addPart() {
    const name = (partName === 'custom' ? customPart : partName).trim().replace(/\s+/g, ' ')
    if (!name) return
    if (value.parts.some((part) => part.name.toLowerCase() === name.toLowerCase())) {
      setError('This part is already included. Use a distinct name.')
      return
    }
    setExpandedPart(name)
    update({ parts: [...value.parts, blankPart(name)] })
    setPartName('')
    setCustomPart('')
    setError('')
  }

  async function addChoice(kind, label, partIndex = null) {
    setBusy(true); setError('')
    try {
      const created = await api('/api/v1/product-types/' + value.product_type_id + '/choices', {
        method: 'POST', token, body: { kind, name: label },
      })
      setOptions((before) => ({ ...before, choices: [...before.choices.filter((item) => item.id !== created.id), created] }))
      const key = selectionKeys[kind]
      const item = partIndex === null ? value : value.parts[partIndex]
      const patch = { [key]: [...new Set([...item[key], created.id])] }
      if (partIndex === null) update(patch)
      else updatePart(partIndex, patch)
      return true
    } catch (failure) {
      setError(failure.message)
      return false
    }
    finally { setBusy(false) }
  }

  async function addAttribute() {
    if (!newAttribute.trim()) return
    setBusy(true); setError('')
    try {
      await api('/api/v1/product-types/' + value.product_type_id + '/attributes', {
        method: 'POST', token, body: { name: newAttribute.trim() },
      })
      const fresh = await api('/api/v1/product-types/' + value.product_type_id + '/options')
      setOptions(fresh)
      setNewAttribute('')
      setAttributeTarget(undefined)
    } catch (failure) { setError(failure.message) }
    finally { setBusy(false) }
  }

  function attributeCreator(target) {
    if (curated) return null

    function choose(nextTarget) {
      setNewAttribute('')
      setAttributeTarget(nextTarget)
    }

    if (attributeTarget !== target) {
      return <button type="button" className="portal-text-button" disabled={busy}
        onClick={() => choose(target)}>+ Add New Attribute</button>
    }

    return <div className="portal-inline">
      <input aria-label="Attribute name" maxLength={80} placeholder="Attribute name, e.g. Pattern"
        value={newAttribute} disabled={busy} onChange={(event) => setNewAttribute(event.target.value)} />
      <button type="button" disabled={busy || !newAttribute.trim()} onClick={addAttribute}>Add</button>
      <button type="button" disabled={busy} onClick={() => choose(undefined)}>Cancel</button>
      <small>This attribute can be reused on other crafts of this product type.</small>
    </div>
  }

  async function addAttributeOption(attributeId, entered, partIndex = null) {
    setBusy(true); setError('')
    try {
      const option = await api('/api/v1/product-types/' + value.product_type_id + '/attributes/' + attributeId + '/options', {
        method: 'POST', token, body: { value: entered },
      })
      setOptions((previous) => ({ ...previous, attributes: previous.attributes.map((a) =>
        a.id === attributeId ? { ...a, options: [...a.options.filter((o) => o.id !== option.id), option] } : a,
      ) }))
      const item = partIndex === null ? value : value.parts[partIndex]
      const patch = { attribute_option_ids: [...new Set([...item.attribute_option_ids, option.id])] }
      if (partIndex === null) update(patch)
      else updatePart(partIndex, patch)
      return true
    } catch (failure) {
      setError(failure.message)
      return false
    }
    finally { setBusy(false) }
  }

  async function upload(event) {
    const input = event.currentTarget
    const files = Array.from(input.files || [])
    input.value = ''
    if (!files.length) return
    if (files.length + value.images.length > 10) {
      setPhotoError('You can add up to 10 photos.')
      return
    }
    setPhotoError('')
    setUploadingPhotos(true)
    setBusy(true)
    const failures = []
    try {
      for (const file of files) {
        try {
          const form = new FormData()
          form.append('file', await prepareCameraJpeg(file))
          const response = await api('/api/v1/images', { method: 'POST', token, body: form })
          const photo = { image_url: response.image_url, caption: '', source_name: '', source_url: '' }
          setValue((previous) => ({ ...previous, images: [...previous.images, photo] }))
          setDirty(true)
        } catch (failure) {
          failures.push(file.name + ': ' + failure.message)
        }
      }
      setPhotoError(failures.join(' · '))
    } finally {
      setUploadingPhotos(false)
      setBusy(false)
    }
  }

  function reorder(index, change) {
    const target = index + change
    if (target < 0 || target >= value.images.length) return
    const images = [...value.images]
    ;[images[index], images[target]] = [images[target], images[index]]
    const cover_index = value.cover_index === index ? target : value.cover_index === target ? index : value.cover_index
    update({ images, cover_index })
  }

  async function lookUpPlace(event, target = 'origin') {
    event.preventDefault()
    const searchTerm = target === 'photo' ? value.photographed_at : query
    if (!searchTerm?.trim()) return
    if (Date.now() - lastLookup.current < 1200) {
      setNotice('Please allow at least one second between place searches')
      return
    }
    lastLookup.current = Date.now()
    setLookupTarget(target)
    setSearching(true); setError(''); setPlaceResults([])
    try {
      const params = new URLSearchParams({ q: searchTerm.trim(), format: 'jsonv2', limit: '5' })
      const response = await fetch('https://nominatim.openstreetmap.org/search?' + params.toString())
      if (!response.ok) throw new Error('Location search unavailable; try again later')
      const found = await response.json()
      setPlaceResults(found)
      if (!found.length) setNotice('No places found')
    } catch (failure) { setError(failure.message) }
    finally { setSearching(false) }
  }

  const isPublished = initial?.status === 'published'

  async function save(status) {
    const createDraftCopy = status === 'draft' && isPublished
    setError(''); setNotice('')
    if (addingType) { setError('Add or cancel the new product type before saving.'); return }
    const activeParts = descriptionMode === 'parts' ? value.parts : []
    if (status === 'published') {
      const missing = []
      if (!value.photographed_at?.trim()) missing.push('Photographed At')
      if (!value.images.length) missing.push('Photographs')
      if (!value.name.trim()) missing.push('Product Name')
      if (productionSteps.some((step) => !step.title.trim() || !step.explanation.trim())) {
        missing.push('Title and explanation for each production step')
      }
      if (!value.location.place_name || (!originUnknown && !hasPoint)) missing.push('Cultural Origin')
      if (descriptionMode === 'whole' && !value.cultural_story.trim()) missing.push('Cultural story')
      if (descriptionMode === 'parts' && !activeParts.length) missing.push('At least one part')
      for (const [label, key] of [
        ['Materials', selectionKeys.material], ['Techniques', selectionKeys.technique],
        ['Production Process', selectionKeys.process],
      ]) {
        if (![value, ...activeParts].some((item) => item[key].length)) missing.push(label)
      }
      if (missing.length) {
        setError('Complete these fields before publishing: ' + missing.join(', ') + '.')
        return
      }
    }
    if (!createDraftCopy && descriptionMode === 'whole' && initial?.parts?.length &&
        !window.confirm('Saving as a whole craft will remove its saved parts. Continue?')) return
    setBusy(true)
    try {
      const payload = { ...value, status, description_mode: descriptionMode,
        description: value.description && {
          ...value.description,
          custom_category: activeFamily === 'Other' ? value.description.custom_category?.trim() || '' : '',
        },
        parts: activeParts,
        location: {
        ...value.location, latitude: hasPoint ? Number(value.location.latitude) : null,
        longitude: hasPoint ? Number(value.location.longitude) : null,
      }, images: value.images.map(({ image_url, caption, source_name, source_url }) => ({ image_url, caption, source_name, source_url })) }
      const replaceExisting = Boolean(initial) && !createDraftCopy
      const path = replaceExisting ? '/api/v1/users/me/products/' + initial.id : '/api/v1/products'
      const result = await api(path, { method: replaceExisting ? 'PUT' : 'POST', token, body: payload })
      setDirty(false)
      onSave(result.status)
    } catch (failure) { setError(failure.message) }
    finally { setBusy(false) }
  }

  const subtype = options.attributes.find((attribute) => attribute.name === 'Subtype')
  const subtypeIds = subtype?.options.map((option) => option.id) || []
  const selectedSubtype = subtype?.options.find((option) => value.attribute_option_ids.includes(option.id))
  const lat = Number(value.location.latitude)
  const lon = Number(value.location.longitude)
  const originUnknown = value.location.place_name === unknownOrigin
  const hasPoint = !originUnknown && value.location.latitude != null && value.location.longitude != null && value.location.place_name && value.location.latitude !== '' && value.location.longitude !== ''

  return (
    <main className="portal-page portal-form-page" data-unsaved={dirty ? "true" : "false"}>
      <div className="portal-section-head">
        <div><h1>{initial ? 'Edit Craft' : 'Add a New Craft'}</h1></div>
        <button type="button" className="portal-outline" onClick={() => {
          if (!dirty || window.confirm('Discard unsaved changes?')) onCancel()
        }}>Back</button>
      </div>
      <section className="portal-panel portal-form craft-editor-section craft-identity-panel" aria-labelledby="craft-identity-heading">
        <header className="craft-editor-heading">
          <h2 id="craft-identity-heading">1. Identity and location</h2>
          <p className="portal-muted">Required for publishing. You can save your progress as a draft.</p>
        </header>
        <section className="craft-identity-group" aria-labelledby="craft-photos">
          <h3 id="craft-photos">Photos *</h3>
          <p className="portal-muted">Upload up to 10 photos in JPG, PNG, WebP or HEIC/HEIF format. Maximum 25 MB per photo.</p>
          <input aria-label="Upload craft photos" type="file" accept="image/*,.heic,.heif" multiple onChange={upload} disabled={busy || value.images.length >= 10} />
          {uploadingPhotos && <p role="status">Uploading photos…</p>}
          {photoError && <p className="portal-error" role="alert">{photoError}</p>}
          {photoIndex !== null && <PhotoViewer images={value.images} index={photoIndex} onIndex={setPhotoIndex} onClose={() => setPhotoIndex(null)} />}
          <div className="portal-photo-list">
            {value.images.map((image, index) => <div className="portal-photo" key={image.image_url}>
              <button type="button" className="photo-open" aria-label={'Enlarge photo ' + (index + 1)} onClick={() => setPhotoIndex(index)}><img src={mediaUrl(image.image_url)} alt={'Uploaded photo ' + (index + 1)} /></button>
              <div className="portal-photo-actions">
                <label><input type="radio" name="cover" checked={value.cover_index === index} onChange={() => update({ cover_index: index })} /> Cover</label>
                <button type="button" onClick={() => reorder(index, -1)} disabled={index === 0}>↑</button>
                <button type="button" onClick={() => reorder(index, 1)} disabled={index === value.images.length - 1}>↓</button>
                <button type="button" onClick={() => { const images = value.images.filter((_, i) => i !== index); update({ images, cover_index: Math.max(0, Math.min(value.cover_index, images.length - 1)) }) }}>×</button>
              </div>
              <input placeholder="Optional caption" value={image.caption || ''} onChange={(event) => update({ images: value.images.map((a, i) => i === index ? { ...a, caption: event.target.value } : a) })} />
              <input placeholder="Optional photo source" value={image.source_name || ''} onChange={(event) => update({ images: value.images.map((a, i) => i === index ? { ...a, source_name: event.target.value } : a) })} />
              <input placeholder="Optional source URL (HTTPS)" type="url" value={image.source_url || ''} onChange={(event) => update({ images: value.images.map((a, i) => i === index ? { ...a, source_url: event.target.value } : a) })} />
            </div>)}
          </div>
        </section>
        <section className="craft-identity-group" aria-labelledby="craft-name-type">
          <h3 id="craft-name-type">Name and product type</h3>
          <label>Cultural Story<textarea rows={7} maxLength={5000} value={value.cultural_story}
                onChange={(event) => update({ cultural_story: event.target.value })}
                placeholder="What do you remember about making, receiving, or using this craft? Start with one moment: where were you, who was there, and what stayed with you?" /></label>
          <p className="portal-muted">If someone told you the story or you found it in a source, credit them here. Label imagined stories as fictional.</p>
          <div className="portal-inline">
            <label>Your relationship to the story
              <select value={value.description?.story_relationship || ''}
                onChange={(event) => update({ description: { ...value.description, story_relationship: event.target.value || null } })}>
                <option value="">Unspecified</option>
                <option value="personal">Personal</option>
                <option value="family">Family</option>
                <option value="community">Community</option>
                <option value="observed">Observed</option>
              </select>
            </label>
            <label>How do you know this story?
              <select value={value.description?.story_basis || ''}
                onChange={(event) => update({ description: { ...value.description, story_basis: event.target.value || null } })}>
                <option value="">Unspecified</option>
                <option value="firsthand">Firsthand recollection or observation</option>
                <option value="attributed">Told by someone or attributed to a source</option>
                <option value="fictional">Fictional or imagined</option>
              </select>
            </label>
          </div>
          <label>Product Name<input maxLength={100} value={value.name} onChange={(event) => update({ name: event.target.value })} /></label>
          <div>
            <div className="portal-inline">
              <label>Tags
                <input value={tagInput} maxLength={40} placeholder="e.g. family keepsake"
                  disabled={busy || tags.length >= 12}
                  onChange={(event) => { setTagInput(event.target.value); setTagNotice('') }}
                  onKeyDown={(event) => {
                    if (event.key !== 'Enter' || event.nativeEvent.isComposing) return
                    event.preventDefault()
                    addTag()
                  }} />
              </label>
              <button type="button" disabled={busy || !tagInput.trim() || tags.length >= 12} onClick={addTag}>Add tag</button>
            </div>
            {tagNotice && <p role="status">{tagNotice}</p>}
            {tags.length > 0 && <div className="portal-tags">
              {tags.map((tag) => <span key={tag}>{tag}{' '}
                <button type="button" disabled={busy} aria-label={'Remove tag ' + tag}
                  onClick={() => { updateTags(tags.filter((item) => item !== tag)); setTagNotice('') }}>×</button>
              </span>)}
            </div>}
          </div>
          <CatalogChoices label="Craft colors" choices={options.physical_options?.colors} selected={value.description?.colors}
            disabled={busy} allowOther otherField="Colors" description={value.description}
            onDescriptionChange={(description) => update({ description })}
            onChange={(colors, clear) => update({ description: {
              ...(clear ? withOtherDetail(value.description, 'Colors', '') : value.description), colors,
            } })} />
          <label>Category<select aria-label="Category" value={activeFamily} disabled={busy} onChange={(event) => {
            const category = event.target.value
            const first = types.find((type) => category === 'Home and Living' ? type.home_group : type.category === category)
            if (first && setType(first.id)) { setFamily(category); setHomeGroup(first.home_group || '') }
          }}>
            {families.map((category) => <option key={category}>{category}</option>)}
          </select></label>
          {activeFamily === 'Other' && <label>Custom category name (optional)
            <input value={value.description?.custom_category || ''} maxLength={80} disabled={busy}
              onChange={(event) => update({ description: { ...value.description, custom_category: event.target.value } })} />
          </label>}
          {activeFamily === 'Home and Living' && <label>Product group<select aria-label="Product group" value={activeGroup} disabled={busy}
            onChange={(event) => {
              const group = event.target.value
              const first = types.find((type) => type.home_group === group)
              if (first && setType(first.id)) setHomeGroup(group)
            }}>
            {homeGroups.map((group) => <option key={group}>{group}</option>)}
          </select></label>}
          <label>Product Type<select aria-label="Product Type" disabled={busy} value={addingType ? 'custom' : value.product_type_id} onChange={(event) => {
            if (event.target.value === 'custom') setAddingType(true)
            else if (setType(event.target.value)) setAddingType(false)
          }}>
            {typeChoices.map((type) => <option value={type.id} key={type.id}>{type.label || type.name}</option>)}
            {activeFamily && <option value="custom">Other / Add new type</option>}
          </select></label>
          {addingType && <div>
            <label>New product type
              <input value={newTypeName} maxLength={80} disabled={busy}
                onChange={(event) => setNewTypeName(event.target.value)} />
            </label>
            <button type="button" className="portal-outline" onClick={addProductType}
              disabled={busy || !newTypeName.trim()}>Add product type</button>
            <button type="button" className="portal-text-button" onClick={() => setAddingType(false)}
              disabled={busy}>Cancel</button>
          </div>}
        </section>
        <section className="craft-identity-group" aria-labelledby="craft-location">
          <h3 id="craft-location">Locations</h3>
          <label>Production year / start year (optional)<input type="number" min={-10000} max={3000} value={value.production_year ?? ''}
            onChange={(event) => update({ production_year: event.target.value === '' ? null : Number(event.target.value) })} /></label>
          <label>Production end year (optional)<input type="number" min={-10000} max={3000} value={value.production_year_end ?? ''}
            onChange={(event) => update({ production_year_end: event.target.value === '' ? null : Number(event.target.value) })} /></label>
          <label>Photographed At *<input maxLength={200} value={value.photographed_at || ''}
            onChange={(event) => update({ photographed_at: event.target.value, photo_latitude: null, photo_longitude: null })} /></label>
          <button type="button" className="portal-outline" disabled={searching || !value.photographed_at?.trim()}
            onClick={(event) => lookUpPlace(event, 'photo')}>Find photographed location on map</button>
          {value.photo_latitude != null && <p className="portal-muted">Photographed location pinned</p>}
          {lookupTarget === 'photo' && placeResults.length > 0 && <div className="portal-places">{placeResults.map((place) => <button type="button" key={place.place_id}
            onClick={() => { update({ photographed_at: place.display_name, photo_latitude: Number(place.lat), photo_longitude: Number(place.lon) }); setPlaceResults([]) }}>{place.display_name}</button>)}</div>}
          <h4>Cultural Origin *</h4>
          <label className="portal-check"><input type="checkbox" checked={originUnknown}
            onChange={(event) => update({ location: { place_name: event.target.checked ? unknownOrigin : '',
              latitude: '', longitude: '' } })} /> Origin is unverified</label>
          <div className="portal-inline"><input aria-label="Find location" placeholder="Search a town, region, or country" value={query}
            onChange={(event) => setQuery(event.target.value)} /><button type="button" disabled={searching || originUnknown} onClick={lookUpPlace}>{searching ? 'Searching...' : 'Find location'}</button></div>
          {lookupTarget === 'origin' && !originUnknown && placeResults.length > 0 && <div className="portal-places">{placeResults.map((place) => <button key={place.place_id} type="button"
            onClick={() => { update({ location: { place_name: place.display_name, latitude: Number(place.lat), longitude: Number(place.lon) } }); setPlaceResults([]) }}>
            {place.display_name}</button>)}</div>}
          <p className="portal-muted">Selected: {value.location.place_name || 'No location selected'}</p>
          <CraftMap title="Photographed location" latitude={value.photo_latitude} longitude={value.photo_longitude} />
          {hasPoint && <CraftMap title="Cultural origin" latitude={lat} longitude={lon} />}
        </section>
      </section>
      <section className="portal-panel portal-form craft-editor-section" aria-labelledby="craft-description-heading">
        <h2 id="craft-description-heading">2. Describe the craft</h2>
        <label>Subtype (optional)<select aria-label="Subtype (optional)" value={selectedSubtype?.id || (writeSubtype ? 'custom' : '')}
          onChange={(event) => {
            const option = subtype?.options.find((item) => String(item.id) === event.target.value)
            const custom = event.target.value === 'custom' || isCustomSubtype(option?.value)
            setWriteSubtype(custom)
            update({
              attribute_option_ids: [...value.attribute_option_ids.filter((id) => !subtypeIds.includes(id)), ...(option ? [option.id] : [])],
              description: custom ? value.description : withOtherDetail(value.description, 'Subtype', ''),
            })
          }}>
          <option value="">Select a subtype</option>
          {subtype?.options.map((option) => <option key={option.id} value={option.id}>{isCustomSubtype(option.value) ? 'Other' : option.value}</option>)}
          {!subtype?.options.some((option) => isCustomSubtype(option.value)) && <option value="custom">Other</option>}
        </select></label>
        {(writeSubtype || isCustomSubtype(selectedSubtype?.value)) && <OtherDetailInput field="Subtype" description={value.description}
          onChange={(description) => update({ description })} disabled={busy} />}
        <fieldset className="portal-fieldset">
          <legend>How would you describe this craft?</legend>
          <div className="portal-checks">
            <label className="portal-check"><input type="radio" name="description-mode" checked={descriptionMode === 'whole'}
              onChange={() => { setDescriptionMode('whole'); setDirty(true) }} /> Describe as a whole</label>
            <label className="portal-check"><input type="radio" name="description-mode" checked={descriptionMode === 'parts'}
              onChange={() => { setDescriptionMode('parts'); setDirty(true) }} /> Describe by parts</label>
          </div>
        </fieldset>
        {descriptionMode === 'parts' ? (
          <details className="craft-section" open>
            <summary>Parts ({value.parts.length})</summary>
            <div className="craft-section-fields">
              {value.parts.length < 20 && <>
                <p className="portal-muted">Choose a suggested part or name your own. Each part can have its own materials, tools and measurements.</p>
                <div className="portal-inline">
                <select aria-label="Part to add" value={partName} onChange={(event) => setPartName(event.target.value)}>
                  <option value="">Select a part</option>
                  {(options.part_suggestions || []).filter((name) => !value.parts.some((part) => part.name === name))
                    .map((name) => <option key={name} value={name}>{name}</option>)}
                  <option value="custom">Add a custom part…</option>
                </select>
                {partName === 'custom' && <label>Custom part name
                  <input aria-label="Part name" placeholder="e.g. Ring pull" maxLength={80} value={customPart}
                    onChange={(event) => setCustomPart(event.target.value)}
                    onKeyDown={(event) => {
                      if (event.key !== 'Enter' || event.nativeEvent.isComposing) return
                      event.preventDefault()
                      if (!busy) addPart()
                    }} />
                </label>}
                <button type="button" disabled={busy || !partName || (partName === 'custom' && !customPart.trim())}
                  onClick={addPart}>Add Part</button>
                </div>
              </>}
              {value.parts.map((part, index) => {
                const namedAttributes = options.part_attributes?.[part.name]
                const attributes = namedAttributes
                  ? options.attributes.filter((attribute) => namedAttributes.includes(attribute.name)
                    || !Object.values(options.part_attributes).flat().includes(attribute.name)
                    || attribute.options.some((option) => part.attribute_option_ids.includes(option.id)))
                  : options.attributes
                return <details className="craft-part" key={part.name} open={part.name === expandedPart}>
                  <summary>{part.name}</summary>
                  <div className="craft-section-fields">
                    {part.name.trim().toLowerCase() === 'binding' && <p className="portal-muted">
                      Binding is a strip or wrapping that finishes an edge or holds parts together.
                    </p>}
                    <button type="button" className="portal-text-button" disabled={busy}
                      onClick={() => update({ parts: value.parts.filter((_, i) => i !== index) })}>Remove {part.name}</button>
                    <DescriptionFields choices={options.physical_options} value={part.description} disabled={busy} onChange={(description) => updatePart(index, { description })} />
                    <CustomMeasurements value={part.description} disabled={busy}
                      onChange={(description) => updatePart(index, { description })} />
                    {[['Materials', 'material'], ['Techniques', 'technique'], ['Production Process', 'process']].map(([title, kind]) =>
                      <ChoiceGroup key={kind} title={title} kind={kind} choices={options.choices}
                        selected={part[selectionKeys[kind]]} busy={busy}
                        onAdd={curated ? undefined : (selectedKind, label) => addChoice(selectedKind, label, index)}
                        onChange={(ids) => updatePart(index, { [selectionKeys[kind]]: ids })} />)}
                    <MakingTools choices={options.physical_options?.tools} value={part.description} disabled={busy}
                      onChange={(description) => updatePart(index, { description })} />
                    {attributes.filter((attribute) => attribute.name !== 'Subtype').map((attribute) => <AttributeRow key={attribute.id} attribute={attribute}
                      selected={part.attribute_option_ids} busy={busy} description={part.description}
                      onDescriptionChange={(description) => updatePart(index, { description })}
                      onToggle={(id, description) => updatePart(index, { attribute_option_ids: toggle(part.attribute_option_ids, id), description })}
                      onAdd={curated ? undefined : (entered) => addAttributeOption(attribute.id, entered, index)} />)}
                    {attributeCreator(part.name)}
                  </div>
                </details>
              })}
            </div>
          </details>
        ) : <>
          <details className="craft-section">
            <summary>Appearance and measurements</summary>
            <div className="craft-section-fields">
              <DescriptionFields showColors={false} choices={options.physical_options} value={value.description} disabled={busy} onChange={(description) => update({ description })} />
              <h3>Product Type Attributes</h3>
              {options.attributes.filter((attribute) => attribute.name !== 'Subtype').map((attribute) => <AttributeRow key={attribute.id} attribute={attribute}
                selected={value.attribute_option_ids} description={value.description}
                onDescriptionChange={(description) => update({ description })}
                onToggle={(id, description) => update({ attribute_option_ids: toggle(value.attribute_option_ids, id), description })}
                onAdd={curated ? undefined : (entered) => addAttributeOption(attribute.id, entered)} busy={busy} />)}
              {attributeCreator(null)}
            </div>
          </details>
          <details className="craft-section">
            <summary>Materials and making</summary>
            <div className="craft-section-fields">
              <ChoiceGroup title="Materials" kind="material" choices={options.choices} selected={value.material_ids} busy={busy}
                onAdd={curated ? undefined : addChoice} onChange={(ids) => update({ material_ids: ids })} />
              <ChoiceGroup title="Techniques" kind="technique" choices={options.choices} selected={value.technique_ids} busy={busy}
                onAdd={curated ? undefined : addChoice} onChange={(ids) => update({ technique_ids: ids })} />
              <ChoiceGroup title="Production Process" kind="process" choices={options.choices} selected={value.production_process_ids} busy={busy}
                onAdd={curated ? undefined : addChoice} onChange={(ids) => update({ production_process_ids: ids })} />
              <MakingTools choices={options.physical_options?.tools} value={value.description} disabled={busy} onChange={(description) => update({ description })} />
            </div>
          </details>
        </>}
        <ProductionStepsEditor steps={productionSteps} disabled={busy}
          onChange={(steps) => update({ description: { ...value.description, production_steps: steps } })} />
        {error && <p role="alert" className="portal-error">{error}</p>}
        {notice && <p role="status">{notice}</p>}
        <div className="portal-save-actions">
          <button type="button" disabled={busy} className="portal-outline" onClick={() => save('draft')}>
            {isPublished ? 'Save Draft Copy' : 'Save as Draft'}
          </button>
          <button type="button" disabled={busy} className="portal-primary" onClick={() => save('published')}>{busy ? 'Saving…' : isPublished ? 'Update published craft' : 'Publish'}</button>
        </div>
      </section>
    </main>
  )
}

function ProductionStepsEditor({ steps, disabled, onChange }) {
  function edit(index, field, value) {
    onChange(steps.map((step, position) => position === index ? { ...step, [field]: value } : step))
  }

  function move(index, offset) {
    const reordered = [...steps]
    const destination = index + offset
    reordered[index] = steps[destination]
    reordered[destination] = steps[index]
    onChange(reordered)
  }

  return <details className="craft-section">
    <summary>Production steps{steps.length > 0 && ' (' + steps.length + ')'}</summary>
    <div className="craft-section-fields">
      <p className="portal-muted">Optional. Describe how the craft was made in the order the work was done.</p>
      {steps.map((step, index) => <fieldset key={index} className="portal-fieldset" disabled={disabled}>
        <legend>Step {index + 1}</legend>
        <label>Step {index + 1} title
          <input value={step.title} maxLength={100} onChange={(event) => edit(index, 'title', event.target.value)} />
        </label>
        <label>Step {index + 1} explanation
          <textarea rows={3} value={step.explanation} maxLength={1000}
            onChange={(event) => edit(index, 'explanation', event.target.value)} />
        </label>
        <div className="portal-actions">
          <button type="button" className="portal-outline" aria-label={'Move step ' + (index + 1) + ' up'}
            disabled={index === 0} onClick={() => move(index, -1)}>Move up</button>
          <button type="button" className="portal-outline" aria-label={'Move step ' + (index + 1) + ' down'}
            disabled={index === steps.length - 1} onClick={() => move(index, 1)}>Move down</button>
          <button type="button" className="portal-text-button" aria-label={'Remove step ' + (index + 1)}
            onClick={() => onChange(steps.filter((_, position) => position !== index))}>Remove</button>
        </div>
      </fieldset>)}
      <button type="button" className="portal-outline" disabled={disabled || steps.length >= 20}
        onClick={() => onChange([...steps, { title: '', explanation: '' }])}>Add step</button>
      {steps.length >= 20 && <p className="portal-muted">Maximum 20 steps.</p>}
    </div>
  </details>
}

const attributeHelp = new Map([
  ['Surface finish', 'Describe the treatment or appearance of the outer surface.'],
  ['Board Pattern', 'Describe the arrangement of squares and any border motifs on the board.'],
  ['Quilt structure', 'Describe how the quilt top is constructed, for example from joined pieces or a continuous cloth.'],
  ['Weave structure', 'Describe how the strands interlace or join to form the object.'],
])

function AttributeRow({ attribute, selected, onToggle, onAdd, busy, description, onDescriptionChange }) {
  const [custom, setCustom] = useState('')
  const [adding, setAdding] = useState(false)
  return <fieldset className="portal-fieldset"><legend>{attribute.name}</legend>
    {attributeHelp.has(attribute.name) && <p className="portal-muted">{attributeHelp.get(attribute.name)}</p>}
    <div className="portal-checks">
      {attribute.options.map((option) => <label key={option.id} className="portal-check">
        <input type="checkbox" checked={selected.includes(option.id)} onChange={() => {
          const otherRemains = attribute.options.some((item) => isOtherOption(item.value) &&
            (item.id === option.id ? !selected.includes(item.id) : selected.includes(item.id)))
          onToggle(option.id, otherRemains ? description : withOtherDetail(description, attribute.name, ''))
        }} />{option.value}
      </label>)}
    </div>
    {attribute.options.some((option) => selected.includes(option.id) && isOtherOption(option.value)) &&
      <OtherDetailInput field={attribute.name} description={description} onChange={onDescriptionChange} disabled={busy} />}
    {onAdd && (adding ? <div className="portal-inline">
      <input value={custom} disabled={busy} maxLength={80} placeholder="Other / Add New" onChange={(event) => setCustom(event.target.value)} />
      <button type="button" disabled={busy || !custom.trim()} onClick={async () => { if (await onAdd(custom.trim())) setCustom('') }}>Add</button>
      <button type="button" onClick={() => setAdding(false)}>Cancel</button>
    </div> : <button type="button" className="portal-text-button" onClick={() => setAdding(true)}>Other / Add New</button>)}
  </fieldset>
}
