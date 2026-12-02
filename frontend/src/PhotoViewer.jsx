import { useEffect, useRef, useState } from 'react'
import { mediaUrl } from './api'
import './PhotoViewer.css'

export function PhotoCredit({ photo }) {
  if (!photo) return null
  const sourceUrl = /^https?:\/\//i.test(photo.source_url || '') ? photo.source_url : null
  if (!photo.caption && !photo.source_name && !sourceUrl) return null
  return <div className="craft-photo-credit">
    {photo.caption && <p>{photo.caption}</p>}
    {photo.source_name && <p>Photo credit: {photo.source_name}</p>}
    {sourceUrl && <a href={sourceUrl} target="_blank" rel="noreferrer">Photo source</a>}
  </div>
}

export function usePhotoSwipe(change, enabled) {
  const start = useRef(null)
  return {
    onTouchStart(event) {
      start.current = enabled && event.touches.length === 1 ? event.touches[0] : null
    },
    onTouchCancel() { start.current = null },
    onTouchEnd(event) {
      const first = start.current
      start.current = null
      if (!enabled || !first || event.touches.length) return
      const last = event.changedTouches[0]
      const distance = last.clientX - first.clientX
      if (Math.abs(distance) >= 48 && Math.abs(distance) > Math.abs(last.clientY - first.clientY)) {
        change(distance < 0 ? 1 : -1)
      }
    },
  }
}

export default function PhotoViewer({ images, index, onIndex, onClose }) {
  const dialog = useRef(null)
  const [zoom, setZoom] = useState(1)
  useEffect(() => {
    const element = dialog.current
    element.showModal()
    return () => element.close()
  }, [])

  function closeViewer() {
    dialog.current.close()
    onClose()
  }

  function change(offset) {
    setZoom(1)
    onIndex((index + offset + images.length) % images.length)
  }

  const swipe = usePhotoSwipe(change, images.length > 1 && zoom === 1)
  return <dialog ref={dialog} className="craft-viewer" aria-label="Photo viewer" onCancel={(event) => {
      event.preventDefault()
      closeViewer()
    }}
    onKeyDown={(event) => {
      if (images.length > 1 && zoom === 1 && ['ArrowLeft', 'ArrowRight'].includes(event.key)) {
        event.preventDefault()
        change(event.key === 'ArrowRight' ? 1 : -1)
      }
    }}>
    <div key={index} className="craft-viewport" style={{ touchAction: zoom === 1 ? 'pan-y pinch-zoom' : 'auto' }} {...swipe} tabIndex={0} aria-label="Scrollable photograph">
      <img src={mediaUrl(images[index].image_url)} alt={images[index].caption || 'Craft photograph'}
        style={{ width: zoom * 100 + '%', height: zoom * 100 + '%' }} />
    </div>
    <PhotoCredit photo={images[index]} />
    <div className="craft-viewer-actions">
      <button type="button" aria-label="Zoom out" disabled={zoom <= 1} onClick={() => setZoom(zoom - 0.5)}>−</button>
      <output>{zoom * 100}%</output>
      <button type="button" aria-label="Zoom in" disabled={zoom >= 4} onClick={() => setZoom(zoom + 0.5)}>+</button>
      <button type="button" onClick={() => setZoom(1)}>Reset</button>
      {images.length > 1 && <><button type="button" onClick={() => change(-1)}>Previous</button>
        <span>{index + 1} / {images.length}</span><button type="button" onClick={() => change(1)}>Next</button></>}
      <button type="button" onClick={closeViewer}>Close</button>
    </div>
  </dialog>
}
