const dimensions = ['Length', 'Width', 'Height', 'Depth', 'Thickness', 'Diameter']

export function DescriptionFields({ value, onChange, disabled }) {
  const description = value || {}
  const measurements = description.measurements || { unit: 'cm' }
  function update(fields) {
    onChange({ ...description, ...fields })
  }

  return <details className="portal-fieldset">
    <summary>Appearance, measurements and making notes</summary>
    <fieldset className="portal-fieldset" disabled={disabled}>
      <legend>Physical description</legend>
      <label>Form
        <select value={description.form || ''} onChange={(e) => update({ form: e.target.value || null })}>
          <option value="">Not specified</option>
          <option value="2D">2D (flat or surface design)</option>
          <option value="3D">3D (physical object)</option>
        </select>
      </label>
      <label>Colors (separate with commas)
        <input maxLength={650} value={description.colorText ?? (description.colors || []).join(', ')}
          onChange={(e) => update({ colorText: e.target.value })} />
      </label>
      <label>Measurement unit
        <select value={measurements.unit || 'cm'} onChange={(e) => update({ measurements: { ...measurements, unit: e.target.value } })}>
          <option value="mm">Millimetres (mm)</option>
          <option value="cm">Centimetres (cm)</option>
          <option value="m">Metres (m)</option>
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
      <label>Appearance
        <textarea maxLength={2000} rows={3} value={description.appearance || ''}
          placeholder="Describe the shape, texture, motifs and where the colors appear."
          onChange={(e) => update({ appearance: e.target.value })} />
      </label>
      <label>Observed making process
        <textarea maxLength={2000} rows={3} value={description.process_observation || ''}
          placeholder="Describe the action, tool and surface you observed."
          onChange={(e) => update({ process_observation: e.target.value })} />
      </label>
    </fieldset>
  </details>
}

export function descriptionPayload(value) {
  if (!value) return null
  const { colorText, ...description } = value
  if (colorText !== undefined) {
    description.colors = [...new Set(colorText.split(',').map((color) => color.trim()).filter(Boolean))]
  }
  return description
}

export function DescriptionDetails({ value }) {
  if (!value) return null
  const measured = dimensions.filter((label) => value.measurements?.[label.toLowerCase()] != null)
  return <div className="portal-attribute">
    {value.form && <p><strong>Form:</strong> {value.form}</p>}
    {value.colors?.length > 0 && <p><strong>Colors:</strong> {value.colors.join(', ')}</p>}
    {measured.length > 0 && <dl>
      {measured.map((label) => <div key={label}>
        <dt>{label}</dt><dd>{value.measurements[label.toLowerCase()]} {value.measurements.unit || 'cm'}</dd>
      </div>)}
    </dl>}
    {value.appearance && <p><strong>Appearance:</strong> {value.appearance}</p>}
    {value.process_observation && <p><strong>Observed making process:</strong> {value.process_observation}</p>}
  </div>
}
