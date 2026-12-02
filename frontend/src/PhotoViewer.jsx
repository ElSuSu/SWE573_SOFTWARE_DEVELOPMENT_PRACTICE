import { useEffect, useRef, useState } from 'react'
import { mediaUrl } from './api'
import './PhotoViewer.css'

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
    <div key={index} className="craft-viewport" tabIndex={0} aria-label="Scrollable photograph">
      <img src={mediaUrl(images[index].image_url)} alt={images[index].caption || 'Craft photograph'}
        style={{ width: zoom * 100 + '%', height: zoom * 100 + '%' }} />
    </div>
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
