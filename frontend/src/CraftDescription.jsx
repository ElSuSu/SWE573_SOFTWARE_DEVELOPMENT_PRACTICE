import { useState } from 'react'

const toolDefinitions = {
  Chisel: 'A cutting tool with a sharpened edge, used to remove or shape material.',
  Mallet: 'A striking tool with a broad head, often used to drive a chisel.',
  Hammer: 'A striking tool used to shape material or drive another tool.',
  'Carving knife': 'A knife used to cut and shape a surface by hand.',
  Brush: 'A tool with bristles used to apply pigment, glaze or finish.',
  Needle: 'A pointed tool used to pass thread through material.',
  Loom: 'A frame or machine that holds threads under tension while they are woven.',
  'Crochet hook': 'A hooked tool that pulls loops of yarn through one another.',
  "Potter's wheel": 'A rotating platform used to shape a clay vessel.',
  Mold: 'A form that shapes material as it is pressed or cast.',
}

const dimensions = ['Length', 'Width', 'Height', 'Depth', 'Thickness', 'Diameter']

export const isOtherOption = (label = '') => /^other\b/i.test(label)

export function withOtherDetail(description, field, text) {
  const details = { ...description?.other_details }
  if (text) details[field] = text
  else delete details[field]
  return { ...description, other_details: details }
}

export function OtherDetailInput({ field, description, onChange, disabled }) {
  return <label>Specify {field.toLowerCase()} (optional)
    <input value={description?.other_details?.[field] || ''} maxLength={200} disabled={disabled}
      onChange={(event) => onChange(withOtherDetail(description, field, event.target.value))} />
  </label>
}

export function OtherDetails({ value }) {
  const entries = Object.entries(value?.other_details || {})
  if (!entries.length) return null
  return <dl>
    {entries.map(([field, text]) => <div key={field}><dt>{field}</dt><dd>{text}</dd></div>)}
  </dl>
}

export function CatalogChoices({ label, choices = [], selected = [], onChange, disabled, description, onDescriptionChange, allowOther = false, otherField = label }) {
  const options = allowOther && !choices.some(isOtherOption) ? [...choices, 'Other'] : choices
  const hasOther = selected.some(isOtherOption)
  function change(next) {
    onChange(next, hasOther && !next.some(isOtherOption))
  }
  return <div>
    <label>{label}
      <select aria-label={label} disabled={disabled || selected.length >= 20} value="" onChange={(e) => {
        if (e.target.value) change([...selected, e.target.value])
      }}>
        <option value="">Choose an option</option>
        {options.filter((choice) => !selected.includes(choice)).map((choice) =>
          <option key={choice} value={choice}>{choice}</option>)}
      </select>
    </label>
    {selected.length > 0 && <div className="portal-tags">
      {selected.map((choice) => <span key={choice}>{choice}{' '}
        <button type="button" disabled={disabled} aria-label={'Remove ' + choice}
          onClick={() => change(selected.filter((item) => item !== choice))}>×</button>
      </span>)}
    </div>}
    {hasOther && onDescriptionChange && <OtherDetailInput field={otherField} description={description}
      onChange={onDescriptionChange} disabled={disabled} />}
  </div>
}

export function DescriptionFields({ value, choices = {}, onChange, disabled, showColors = true }) {
  const description = value || {}
  const measurements = description.measurements || { unit: 'cm' }
  function update(fields) {
    onChange({ ...description, ...fields })
  }

  return <fieldset className="portal-fieldset" disabled={disabled}>
    <legend>Colors and measurements</legend>
    <label>Form
      <select value={description.form || ''} onChange={(e) => update({ form: e.target.value || null })}>
        <option value="">Not specified</option>
        <option value="2D">2D (flat or surface design)</option>
        <option value="3D">3D (physical object)</option>
      </select>
    </label>
    {showColors && <CatalogChoices label="Colors" choices={choices.colors} selected={description.colors} allowOther
      description={description} onDescriptionChange={onChange}
      onChange={(colors, clear) => onChange({ ...(clear ? withOtherDetail(description, 'Colors', '') : description), colors })} />}
    <CatalogChoices label="Surface texture" choices={choices.textures} selected={description.textures}
      description={description} onDescriptionChange={onChange}
      onChange={(textures, clear) => onChange({ ...(clear ? withOtherDetail(description, 'Surface texture', '') : description), textures })} />
    <label>Measurement unit
      <select value={measurements.unit || 'cm'} onChange={(e) => update({ measurements: { ...measurements, unit: e.target.value } })}>
        <option value="mm">Millimetres (mm)</option>
        <option value="cm">Centimetres (cm)</option>
        <option value="m">Metres (m)</option>
        <option value="in">Inches (saved in cm)</option>
      </select>
    </label>
    <div className="portal-photo-list">
      {dimensions.map((label) => {
        const field = label.toLowerCase()
        return <label key={field}>{label}
          <input type="number" min="0" step="any" value={measurements[field] ?? ''}
            onChange={(e) => update({ measurements: { ...measurements, [field]: e.target.value || null } })} />
        </label>
      })}
    </div>
  </fieldset>
}

export function CustomMeasurements({ value, onChange, disabled }) {
  const entries = value?.custom_measurements || []
  const [name, setName] = useState('')
  const [amount, setAmount] = useState('')
  const [unit, setUnit] = useState('')
  const [error, setError] = useState('')
  const label = name.trim().replace(/\s+/g, ' ')

  function add() {
    if (!label || !amount.trim() || !Number.isFinite(Number(amount)) || !unit.trim()) return
    if (entries.some((item) => item.name.toLowerCase() === label.toLowerCase())) {
      setError('Use a distinct measurement name.')
      return
    }
    onChange({ ...value, custom_measurements: [...entries, { name: label, value: Number(amount), unit: unit.trim() }] })
    setName('')
    setAmount('')
    setUnit('')
    setError('')
  }

  return <fieldset className="portal-fieldset" disabled={disabled}>
    <legend>Additional measurements</legend>
    {entries.length > 0 && <ul>
      {entries.map((item) => <li key={item.name}>{item.name}: {item.value} {item.unit}{' '}
        <button type="button" className="portal-text-button" aria-label={'Remove measurement ' + item.name}
          onClick={() => onChange({ ...value, custom_measurements: entries.filter((entry) => entry.name !== item.name) })}>
          Remove
        </button>
      </li>)}
    </ul>}
    {entries.length < 20 && <div className="portal-inline">
      <label>Name<input value={name} maxLength={80} onChange={(event) => setName(event.target.value)} placeholder="e.g. Wall angle" /></label>
      <label>Value<input type="number" step="any" value={amount} onChange={(event) => setAmount(event.target.value)} /></label>
      <label>Unit<input value={unit} maxLength={24} onChange={(event) => setUnit(event.target.value)} placeholder="e.g. °" /></label>
      <button type="button" disabled={!label || !amount.trim() || !unit.trim()} onClick={add}>Add measurement</button>
    </div>}
    {error && <p role="alert">{error}</p>}
  </fieldset>
}

export function MakingTools({ value, choices, onChange, disabled }) {
  const definedTools = (choices || []).filter((tool) => Object.hasOwn(toolDefinitions, tool))
  return <div>
    <CatalogChoices label="Tools" choices={choices} selected={value?.tools} disabled={disabled}
      description={value} onDescriptionChange={onChange}
      onChange={(tools, clear) => onChange({ ...(clear ? withOtherDetail(value, 'Tools', '') : value), tools })} />
    {definedTools.length > 0 && <details className="portal-muted">
      <summary>Tool definitions</summary>
      <dl>{definedTools.map((tool) => <div key={tool}>
        <dt>{tool}</dt><dd>{toolDefinitions[tool]}</dd>
      </div>)}</dl>
    </details>}
  </div>
}

export function DescriptionDetails({ value }) {
  if (!value) return null
  const measured = dimensions.filter((label) => value.measurements?.[label.toLowerCase()] != null)
  return <div className="portal-attribute">
    {value.form && <p><strong>Form:</strong> {value.form}</p>}
    {value.colors?.length > 0 && <p><strong>Colors:</strong> {value.colors.join(', ')}</p>}
    {value.textures?.length > 0 && <p><strong>Surface texture:</strong> {value.textures.join(', ')}</p>}
    {value.tools?.length > 0 && <p><strong>Tools:</strong> {value.tools.join(', ')}</p>}
    {measured.length > 0 && <dl>
      {measured.map((label) => <div key={label}>
        <dt>{label}</dt><dd>{value.measurements[label.toLowerCase()]} {value.measurements.unit || 'cm'}</dd>
      </div>)}
    </dl>}
    {value.custom_measurements?.length > 0 && <dl>
      {value.custom_measurements.map((item) => <div key={item.name}>
        <dt>{item.name}</dt><dd>{item.value} {item.unit}</dd>
      </div>)}
    </dl>}
    <OtherDetails value={value} />
    {value.appearance && <p><strong>Appearance:</strong> {value.appearance}</p>}
    {value.process_observation && <p><strong>Observed making process:</strong> {value.process_observation}</p>}
  </div>
}
