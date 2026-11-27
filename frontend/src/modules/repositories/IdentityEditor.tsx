import { notifyRepositoryResult } from '../notifications/notificationStore'
import { useEffect, useRef, useState } from 'react'
import type { Repository } from './CatalogPage'

export interface GitIdentity { name: string; email: string; ready: boolean }

export function IdentityEditor({ repository, onSaved, onClose }: {
  repository: Repository
  onSaved?: (identity: GitIdentity) => void
  onClose?: () => void
}) {
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [loading, setLoading] = useState(true)
  const [loaded, setLoaded] = useState(false)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [reload, setReload] = useState(0)
  const saving = useRef(false)
  const api = window.pywebview?.api
  const trusted = repository.trust_status === 'trusted'

  useEffect(() => {
    let active = true
    async function load() {
      try {
        const result = await api?.get_repository_identity?.(repository.id)
        if (!active) return
        if (!result?.ok || !result.data) throw new Error(result?.message ?? 'Identidad no disponible.')
        setName(result.data.name); setEmail(result.data.email); setLoaded(true)
      } catch (err) {
        if (active) setError(err instanceof Error ? err.message : 'No se pudo consultar la identidad.')
      } finally { if (active) setLoading(false) }
    }
    if (trusted) void load()
    return () => { active = false }
  }, [api, repository.id, trusted, reload])

  async function save() {
    if (saving.current || !loaded || !trusted) return
    saving.current = true; setLoading(true); setError(''); setNotice('')
    try {
      const result = await notifyRepositoryResult(repository.id, 'Guardar identidad Git', repository.name, () => api?.save_repository_identity?.(repository.id, name.trim(), email.trim()))
      if (!result?.ok || !result.data) throw new Error(result?.message ?? 'No se pudo confirmar el guardado.')
      setName(result.data.name); setEmail(result.data.email); setNotice('Identidad guardada en este repositorio.')
      onSaved?.(result.data)
    } catch (err) {
      setLoaded(false)
      setError(err instanceof Error ? err.message : 'Guardado no confirmado. Recargá.')
    } finally { saving.current = false; setLoading(false) }
  }

  return <section className="identity-editor">
    <h3>Identidad Git · {repository.name}</h3>
    <p>El nombre y el correo aparecerán en tus próximos commits. Solo se guardan en la configuración Git de este repositorio.</p>
    {!trusted ? <p>Autorizá el repositorio desde Resumen para continuar.</p> : <form onSubmit={event => { event.preventDefault(); void save() }}>
      <label>Nombre del autor<input value={name} onChange={event => setName(event.target.value)} required maxLength={200} disabled={loading || !loaded} autoComplete="name" /></label>
      <label>Correo del autor<input type="email" value={email} onChange={event => setEmail(event.target.value)} required maxLength={254} disabled={loading || !loaded} autoComplete="email" /></label>
      <small>Podés usar tu correo privado de GitHub (noreply) para evitar publicar el personal.</small>
      {error && <p role="alert" className="catalog-error">{error}</p>}
      {notice && <p role="status">{notice}</p>}
      <div className="read-actions">
        <button type="submit" className="button primary" disabled={loading || !loaded || !name.trim() || !email.trim()}>{loading ? 'Procesando…' : 'Guardar identidad'}</button>
        <button type="button" className="button" disabled={loading} onClick={() => { setLoaded(false); setLoading(true); setNotice(''); setError(''); setReload(value => value + 1) }}>Recargar</button>
        {onClose && <button type="button" className="button" disabled={loading} onClick={onClose}>Volver</button>}
      </div>
    </form>}
  </section>
}
