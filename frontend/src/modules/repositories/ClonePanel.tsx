import { notifyResult } from '../notifications/notificationStore'
import { useState } from 'react'
import type { Catalog } from './CatalogPage'

export function ClonePanel({ available, onDone }: {
  available: boolean
  onDone: (catalog: Catalog, id: number) => void
}) {
  const [open, setOpen] = useState(false)
  const [url, setUrl] = useState('')
  const [name, setName] = useState('')
  const [parent, setParent] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const api = window.pywebview?.api
  const supported = available && Boolean(api?.choose_clone_parent && api?.clone_repository)

  async function choose() {
    setBusy(true)
    setError('')
    try {
      const response = await api?.choose_clone_parent?.()
      if (response?.cancelled) return
      if (!response?.ok || !response.path) throw new Error(response?.message ?? 'No se pudo seleccionar la carpeta.')
      setParent(response.path)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Error de selección.')
    } finally { setBusy(false) }
  }

  async function clone() {
    setBusy(true)
    setError('')
    try {
      const response = await notifyResult('Clonar repositorio', name.trim(), () => api?.clone_repository?.(url.trim(), parent, name.trim()), result => result.ok && result.data != null && result.repository_id != null)
      if (!response?.ok || !response.data || response.repository_id == null) throw new Error(response?.message ?? 'No se pudo confirmar la clonación.')
      onDone(response.data, response.repository_id)
      setOpen(false)
      setUrl('')
      setName('')
      setParent('')
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Error de clonación.')
    } finally { setBusy(false) }
  }

  return <div className="catalog-details">
    {!open ? <button className="button" disabled={!supported} onClick={() => setOpen(true)}>Clonar repositorio</button> : <form onSubmit={event => { event.preventDefault(); if (supported && !busy && parent && name.trim() && url.trim()) void clone() }}>
      <h3>Clonar repositorio</h3>
      <p>Descargá un repositorio remoto en una carpeta nueva. No se modifican carpetas existentes.</p>
      <label className="clone-field">URL HTTPS<input required type="url" value={url} disabled={busy} placeholder="https://github.com/usuario/proyecto.git" onChange={event => setUrl(event.target.value)} onBlur={() => {
        if (!name) setName(url.trim().match(/\/([A-Za-z0-9_.-]+?)(?:\.git)?\/?$/)?.[1] ?? '')
      }} /></label>
      <label className="clone-field">Nombre de carpeta<input required value={name} maxLength={100} disabled={busy} onChange={event => setName(event.target.value)} /></label>
      <div className="inspection-actions"><button type="button" className="button" disabled={busy || !supported} onClick={() => void choose()}>Elegir carpeta de destino</button><span>{parent || 'Sin seleccionar'}</span></div>
      {parent && name && <p>Se creará la carpeta <strong>{name}</strong> dentro de {parent}.</p>}
      <p>El repositorio quedará pendiente de autorización. Para repositorios privados se requieren credenciales disponibles.</p>
      <div className="inspection-actions"><button type="submit" className="button primary" disabled={!supported || busy || !parent || !name.trim() || !url.trim()}>Clonar y registrar</button><button type="button" className="button" disabled={busy} onClick={() => { setOpen(false); setError('') }}>Cancelar</button></div>
      {busy && <p role="status">Procesando… La clonación puede tardar según el tamaño del repositorio.</p>}
      {error && <p role="alert" className="catalog-error">{error} Si se creó una carpeta, revisala antes de reintentar.</p>}
    </form>}
  </div>
}
