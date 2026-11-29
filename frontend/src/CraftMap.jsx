export default function CraftMap({ title, latitude, longitude, initiallyOpen = false }) {
  if (latitude == null || longitude == null) return null
  const bbox = [longitude - 0.06, latitude - 0.04, longitude + 0.06, latitude + 0.04].join(',')
  const params = new URLSearchParams({ bbox, layer: 'mapnik', marker: [latitude, longitude].join(',') })
  return <details className="craft-section" open={initiallyOpen}>
    <summary>{title} map</summary>
    <div className="craft-section-fields">
      <iframe title={title + ' map'} loading="lazy" className="portal-map"
        src={'https://www.openstreetmap.org/export/embed.html?' + params} />
    </div>
  </details>
}
