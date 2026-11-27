import { notifyResult } from '../notifications/notificationStore'
import { useState } from 'react'
import type { Catalog } from './CatalogPage'

const templates = [
  ['none', 'Sin plantilla'], ['general', 'General'], ['python', 'Python'],
  ['node', 'JavaScript / TypeScript'], ['fullstack', 'Python + JavaScript / TypeScript'],
]

export function CreatePanel({ available, onDone }: {
  available: boolean
  onDone: (catalog: Catalog, id: number) => void
}) {
  const [open, setOpen] = useState(false)
  const [name, setName] = useState('')
  const [parent, setParent] = useState('')
  const [readme, setReadme] = useState(true)
  const [template, setTemplate] = useState('general')
  const [author, setAuthor] = useState('')
  const [email, setEmail] = useState('')
  const [origin, setOrigin] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const api = window.pywebview?.api
  const supported = available && Boolean(api?.choose_clone_parent && api?.create_repository)
  const ready = supported && !busy && Boolean(parent && name.trim()) && Boolean(author.trim()) === Boolean(email.trim())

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

  async function create() {
    setBusy(true)
    setError('')
    try {
      const response = await notifyResult('Crear repositorio', name.trim(), () => api?.create_repository?.(parent, name.trim(), readme, template, author.trim(), email.trim(), origin.trim()), result => result.ok && result.data != null && result.repository_id != null)
      if (!response?.ok || !response.data || response.repository_id == null) throw new Error(response?.message ?? 'No se pudo confirmar la creación.')
      onDone(response.data, response.repository_id)
      setOpen(false)
      setName('')
      setParent('')
      setReadme(true)
      setTemplate('general')
      setAuthor('')
      setEmail('')
      setOrigin('')
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Error de creación.')
    } finally { setBusy(false) }
  }

  return <div className="catalog-details">
    {!open ? <button type="button" className="button" disabled={!supported} onClick={() => setOpen(true)}>Crear repositorio</button> :
      <form onSubmit={event => { event.preventDefault(); if (ready) void create() }}>
        <h3>Crear repositorio local</h3>
        <p>Creá un proyecto desde cero en una carpeta nueva, con la rama inicial <strong>main</strong>.</p>
        <label className="clone-field">Nombre del proyecto<input required value={name} maxLength={100} disabled={busy} placeholder="MiProyecto" onChange={event => setName(event.target.value)} /></label>
        <div className="inspection-actions"><button type="button" className="button" disabled={busy || !supported} onClick={() => void choose()}>Elegir carpeta de destino</button><span>{parent || 'Sin seleccionar'}</span></div>
        {parent && name.trim() && <p>Se creará <strong>{name.trim()}</strong> dentro de {parent}.</p>}
        <label className="create-check"><input type="checkbox" checked={readme} disabled={busy} onChange={event => setReadme(event.target.checked)} /> Crear README.md</label>
        <label className="clone-field">Plantilla .gitignore<select value={template} disabled={busy} onChange={event => setTemplate(event.target.value)}>{templates.map(([value, label]) => <option key={value} value={value}>{label}</option>)}</select></label>
        <details>
          <summary>Configuración inicial (opcional)</summary>
          <label className="clone-field">Nombre del autor<input value={author} maxLength={200} disabled={busy} onChange={event => setAuthor(event.target.value)} /></label>
          <label className="clone-field">Correo del autor<input type="email" value={email} maxLength={254} disabled={busy} onChange={event => setEmail(event.target.value)} /></label>
          <label className="clone-field">Remoto origin (HTTPS)<input type="url" value={origin} maxLength={2048} disabled={busy} placeholder="https://github.com/usuario/proyecto.git" onChange={event => setOrigin(event.target.value)} /></label>
          <p>La URL solo se guarda localmente. No crea un repositorio en GitHub ni realiza un Push.</p>
        </details>
        <p>El repositorio quedará pendiente de autorización. No se realizará un commit automático.</p>
        <div className="inspection-actions"><button type="submit" className="button primary" disabled={!ready}>Crear y registrar</button><button type="button" className="button" disabled={busy} onClick={() => { setOpen(false); setError('') }}>Cancelar</button></div>
        {busy && <p role="status">Procesando…</p>}
        {error && <p role="alert" className="catalog-error">{error} Si se creó una carpeta, revisala antes de reintentar.</p>}
      </form>}
  </div>
}
