import { notifyRepositoryResult } from '../notifications/notificationStore'
import { useEffect, useRef, useState } from 'react'
import { Archive, RefreshCw, Save, Undo2 } from 'lucide-react'
import type { Repository } from './CatalogPage'

export type StashAction = 'save' | 'apply' | 'drop'
interface Entry { oid: string; selector: string; message: string; date: string; base: string; index: string; includes_untracked: boolean }
export interface StashState { branch: string; head: string | null; clean: boolean; tracked_count: number; untracked_count: number; conflicts: boolean; entries: Entry[] }
export interface StashPreview { action: StashAction; selector: string; message: string; entry: Entry | null; branch: string; tracked_count: number; untracked_count: number; token: string }
const labels = { save: 'Guardar temporalmente', apply: 'Recuperar cambios', drop: 'Eliminar entrada' }

export function StashPage({ repository }: { repository: Repository }) {
  const [state, setState] = useState<StashState | null>(null)
  const [preview, setPreview] = useState<StashPreview | null>(null)
  const [message, setMessage] = useState('')
  const [query, setQuery] = useState('')
  const [busy, setBusy] = useState(false)
  const [stale, setStale] = useState(false)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const lock = useRef(false)
  const trusted = repository.trust_status === 'trusted'
  const api = window.pywebview?.api
  useEffect(() => {
    if (!trusted) return
    let active = true
    async function load() {
      try {
        const result = await window.pywebview?.api.get_repository_stashes?.(repository.id)
        if (!active) return
        if (!result?.ok || !result.data) throw new Error(result?.message ?? 'No se pudo consultar stash.')
        setState(result.data)
      } catch (err) { if (active) setError(err instanceof Error ? err.message : 'Error de consulta.') }
    }
    void load()
    return () => { active = false }
  }, [repository.id, trusted])
  async function run(task: () => Promise<void>, mutation = false) {
    if (lock.current || !trusted) return
    lock.current = true; setBusy(true); setError(''); setNotice('')
    try { await task() }
    catch (err) { setPreview(null); if (mutation) setStale(true); setError(err instanceof Error ? err.message : 'Resultado no confirmado. Actualizá.') }
    finally { lock.current = false; setBusy(false) }
  }
  function refresh() {
    void run(async () => {
      setPreview(null)
      const result = await api?.get_repository_stashes?.(repository.id)
      if (!result?.ok || !result.data) throw new Error(result?.message ?? 'Consulta no disponible.')
      setState(result.data); setStale(false)
    }, true)
  }
  function review(action: StashAction, selector = '') {
    void run(async () => {
      const result = await api?.preview_stash_operation?.(repository.id, action, selector, action === 'save' ? message.trim() : '')
      if (!result?.ok || !result.data) throw new Error(result?.message ?? 'No se pudo revisar la operación.')
      setPreview(result.data)
    })
  }
  function execute() {
    if (!preview) return
    const approved = preview
    void run(async () => {
      setPreview(null)
      const result = await notifyRepositoryResult(repository.id, labels[approved.action], repository.name, () => api?.execute_stash_operation?.(repository.id, approved.action, approved.selector, approved.message, approved.token))
      if (!result?.ok || !result.data) throw new Error(result?.message ?? 'Resultado no confirmado. Actualizá.')
      setState(result.data); setStale(false)
      if (approved.action === 'save') setMessage('')
      setNotice(approved.action === 'apply' ? 'Cambios recuperados. La copia sigue guardada.' : `${labels[approved.action]}: operación completada.`)
    }, true)
  }
  const blocked = busy || stale || !!preview || !state || !state.head || state.conflicts
  const entries = state?.entries.filter(e => `${e.selector} ${e.message} ${e.oid}`.toLocaleLowerCase().includes(query.trim().toLocaleLowerCase())) ?? []
  if (!trusted) return <section className="panel standalone"><h3>Stash</h3><p>Autorizá el repositorio desde Resumen.</p></section>
  return <section className="panel standalone branch-page">
    <div className="branch-header"><div><h3><Archive size={20}/> Stash · Cambios temporales</h3><p>{repository.name} · Guardá trabajo sin crear un commit.</p></div><button className="button" disabled={busy} onClick={refresh}><RefreshCw size={16}/> Actualizar</button></div>
    {state && <>
      <div className="branch-active"><div><small>Rama activa</small><strong>{state.branch}</strong><span>{state.tracked_count} cambios rastreados · {state.untracked_count} archivos sin rastrear · {state.entries.length} guardados</span></div></div>
      <h4>Guardar cambios</h4>
      <form className="branch-form" onSubmit={e => { e.preventDefault(); if (!blocked && state.tracked_count && message.trim()) review('save') }}>
        <input aria-label="Descripción de los cambios" placeholder="Ej. Trabajo pendiente en interfaz" maxLength={200} value={message} disabled={blocked} onChange={e => setMessage(e.target.value)}/>
        <button className="button primary" disabled={blocked || !state.tracked_count || !message.trim()}><Save size={16}/> Guardar cambios</button>
      </form>
      <p>Se guardan los cambios preparados y no preparados de archivos rastreados. Los archivos nuevos sin preparar no se incluyen.</p>
      {!state.head && <p>Creá el primer commit para usar Stash.</p>}{state.conflicts && <p>Resolvé los conflictos antes de continuar.</p>}
      <input className="branch-search" aria-label="Buscar cambios guardados" placeholder="Buscar cambios guardados..." value={query} onChange={e => setQuery(e.target.value)}/>
      <h4>Cambios guardados ({entries.length} de {state.entries.length})</h4>
      {entries.map(entry => <div className="branch-row" key={entry.selector}><Archive size={17}/><div className="branch-name"><strong>{entry.message}</strong><span>{entry.selector} · {entry.oid.slice(0, 12)} · {new Date(entry.date).toLocaleString()}</span><span>Base: {entry.base.slice(0, 12)}{entry.includes_untracked ? ' · Incluye archivos no rastreados' : ''}</span>{(!state.clean || entry.base !== state.head || entry.includes_untracked) && <span>{entry.includes_untracked ? 'Recuperación no admitida aún' : entry.base !== state.head ? 'Requiere volver al commit base' : 'Requiere un área de trabajo limpia'}</span>}</div><div className="branch-actions"><button className="button" disabled={blocked || !state.clean || entry.base !== state.head || entry.includes_untracked} onClick={() => review('apply', entry.selector)}><Undo2 size={16}/> Recuperar</button><button className="button" disabled={blocked} onClick={() => review('drop', entry.selector)}>Eliminar</button></div></div>)}
      {!entries.length && <p>{state.entries.length ? 'No hay coincidencias.' : 'No hay cambios guardados.'}</p>}
    </>}
    {preview && <div className="commit-review branch-review"><strong>{labels[preview.action]}</strong><p>{preview.entry ? `${preview.entry.selector} · ${preview.entry.message}` : preview.message}</p>{preview.action === 'save' && <p>Se guardarán {preview.tracked_count} cambios rastreados y se retirarán del área de trabajo. {preview.untracked_count} archivos sin rastrear quedarán intactos.</p>}{preview.action === 'apply' && <p>Se recuperarán los cambios y su preparación. La entrada seguirá guardada.</p>}{preview.action === 'drop' && <p>Se eliminará la entrada seleccionada. Podrías perder definitivamente el trabajo si no existe otra copia.</p>}<div className="branch-actions"><button className="button primary" disabled={busy} onClick={execute}>Confirmar</button><button className="button" disabled={busy} onClick={() => setPreview(null)}>Cancelar</button></div></div>}
    {stale && <p className="read-notice">Actualizá el estado antes de continuar.</p>}{busy && <p role="status">Operación en curso…</p>}{error && <p className="catalog-error" role="alert">{error}</p>}{notice && <p className="read-notice" role="status">{notice}</p>}
  </section>
}
