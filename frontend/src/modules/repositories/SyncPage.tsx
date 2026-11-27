import { notifyRepositoryResult } from '../notifications/notificationStore'
import { useEffect, useRef, useState } from 'react'
import { ArrowDown, ArrowUp, RefreshCw } from 'lucide-react'
import type { Repository } from './CatalogPage'

export type SyncAction = 'fetch' | 'pull' | 'push'
interface Remote { name: string; url: string | null; supported: boolean }
export interface SyncState {
  remotes: Remote[]; remote: Remote | null; branch: string; clean: boolean
  upstream: { remote: string; ref: string } | null; target: string | null
  ahead: number | null; behind: number | null
  can_fetch: boolean; can_pull: boolean; can_push: boolean
  last_fetch_at: string | null; last_pull_at: string | null; last_push_at: string | null
}
export interface SyncPreview {
  action: SyncAction; remote: Remote; branch: string; target: string | null
  upstream: SyncState['upstream']; token: string
}
export interface SyncResponse<T> { ok: boolean; data?: T; message?: string }
const labels = { fetch: 'Fetch', pull: 'Pull', push: 'Push' }
const actions = ['fetch', 'pull', 'push'] as const
const descriptions = { fetch: 'Actualiza las referencias remotas sin cambiar tus archivos.', pull: 'Descarga e integra solo si es posible avanzar sin crear un merge.', push: 'Publica los commits de la rama indicada, sin forzar ni publicar etiquetas.' }

export function SyncPage({ repository, intent }: { repository: Repository; intent: SyncAction | null }) {
  const [state, setState] = useState<SyncState | null>(null)
  const [preview, setPreview] = useState<SyncPreview | null>(null)
  const [url, setUrl] = useState('')
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const [stale, setStale] = useState(false)
  const lock = useRef(false)
  const api = window.pywebview?.api
  const trusted = repository.trust_status === 'trusted'

  useEffect(() => {
    if (!trusted) return
    let active = true
    async function load() {
      try {
        const result = await window.pywebview?.api.get_sync_state?.(repository.id, null)
        if (!active) return
        if (!result?.ok || !result.data) throw new Error(result?.message ?? 'Sincronización no disponible.')
        setState(result.data)
      } catch (err) { if (active) setError(err instanceof Error ? err.message : 'Error de consulta.') }
    }
    void load()
    return () => { active = false }
  }, [repository.id, trusted])

  async function run(task: () => Promise<void>) {
    if (lock.current || !trusted) return
    lock.current = true; setBusy(true); setError(''); setNotice('')
    try { await task() }
    catch (err) { setPreview(null); setStale(true); setError(err instanceof Error ? err.message : 'Resultado no confirmado. Actualizá el estado.') }
    finally { lock.current = false; setBusy(false) }
  }
  function refresh(name: string | null) {
    void run(async () => {
      setPreview(null)
      const result = await api?.get_sync_state?.(repository.id, name)
      if (!result?.ok || !result.data) throw new Error(result?.message ?? 'Consulta no disponible.')
      setState(result.data); setStale(false)
    })
  }
  function review(action: SyncAction) {
    const remote = state?.remote
    if (!remote || stale) return
    void run(async () => {
      const result = await api?.preview_sync?.(repository.id, remote.name, action)
      if (!result?.ok || !result.data) throw new Error(result?.message ?? 'Confirmación no disponible.')
      setPreview(result.data)
    })
  }
  function execute() {
    if (!preview) return
    const approved = preview
    void run(async () => {
      setPreview(null)
      const result = await notifyRepositoryResult(repository.id, labels[approved.action], repository.name, () => api?.synchronize_repository?.(repository.id, approved.remote.name, approved.action, approved.token))
      if (!result?.ok || !result.data) throw new Error(result?.message ?? 'Resultado no confirmado.')
      setState(result.data); setStale(false); setNotice(`${labels[approved.action]} completado correctamente.`)
    })
  }
  function configureOrigin() {
    if (!url.trim() || !window.confirm(`Agregar origin a ${repository.name}: ${url.trim()}?`)) return
    void run(async () => {
      const result = await notifyRepositoryResult(repository.id, 'Configurar remoto', repository.name, () => api?.add_origin?.(repository.id, url.trim()))
      if (!result?.ok || !result.data) throw new Error(result?.message ?? 'No se pudo agregar origin.')
      setState(result.data); setUrl(''); setStale(false); setNotice('Remoto origin agregado.')
    })
  }
  return <section className="panel standalone sync-panel" aria-busy={busy}>
    <div className="read-heading"><div><h3>Sincronización remota</h3><p>{repository.name} · {state?.branch ?? 'Rama sin consultar'}</p></div><button className="button" disabled={busy || !trusted} onClick={() => refresh(state?.remote?.name ?? null)}><RefreshCw size={16}/>Actualizar estado</button></div>
    {!trusted && <p className="read-notice">Autorizá el repositorio desde Resumen antes de sincronizar.</p>}
    {intent && !preview && <p className="read-notice">Seleccioná el remoto y revisá {labels[intent]} antes de ejecutarlo.</p>}
    {state && <div className="sync-body">
      <label className="sync-field">Remoto<select disabled={busy || !!preview} value={state.remote?.name ?? ''} onChange={e => refresh(e.target.value)}>{!state.remotes.length && <option value="">Sin remotos</option>}{state.remotes.map(r => <option key={r.name} value={r.name}>{r.name}{!r.supported ? ' (no admitido)' : ''}</option>)}</select></label>
      <p className="sync-url">{state.remote?.url ?? 'Sin URL HTTPS admitida'}</p>
      {!state.remotes.some(r => r.name === 'origin') && <div className="sync-origin"><input aria-label="URL HTTPS de origin" placeholder="https://github.com/usuario/repositorio.git" value={url} onChange={e => setUrl(e.target.value)} disabled={busy || !!preview}/><button className="button" disabled={busy || !url.trim() || !!preview} onClick={configureOrigin}>Agregar origin</button></div>}
      <div className="sync-metrics"><div><small>Por publicar</small><strong>{state.ahead ?? '—'}</strong></div><div><small>Por descargar</small><strong>{state.behind ?? '—'}</strong></div><div><small>Upstream</small><strong>{state.upstream ? `${state.upstream.remote}/${state.upstream.ref.replace('refs/heads/', '')}` : 'Sin configurar'}</strong></div></div>
      <p>Referencias locales conocidas. Último Fetch confirmado: {state.last_fetch_at ? new Date(state.last_fetch_at).toLocaleString('es-AR') : 'Sin registro'}. Actualizar estado no realiza conexiones remotas.</p><p>Último Pull: {state.last_pull_at ? new Date(state.last_pull_at).toLocaleString('es-AR') : 'Sin registro'} · Último Push: {state.last_push_at ? new Date(state.last_push_at).toLocaleString('es-AR') : 'Sin registro'}.</p>
      {!state.clean && <p>Hay cambios locales. Pull requiere un directorio de trabajo limpio.</p>}
      {state.remote && !state.remote.supported && <p>Este remoto requiere una configuración HTTPS estándar, sin credenciales en la URL ni refspecs personalizados.</p>}
      <div className="sync-actions">{actions.map(action => { const Icon = action === 'fetch' ? RefreshCw : action === 'pull' ? ArrowDown : ArrowUp; return <button key={action} className={`button ${intent === action ? 'primary' : ''}`} disabled={busy || stale || !!preview || !state[`can_${action}`]} onClick={() => review(action)}><Icon size={16}/>{labels[action]}</button> })}</div>
      {preview && <div className="commit-review sync-review"><strong>Confirmar {labels[preview.action]}</strong><p>{descriptions[preview.action]}</p><p>Destino: {preview.remote.name} · {preview.remote.url}</p><p>Rama local: {preview.branch} · destino: {preview.action === 'fetch' ? 'Referencias de ramas remotas' : preview.target ?? 'Sin destino'}</p>{preview.action === 'push' && !preview.upstream && <p>Se configurará el upstream de esta rama al publicar.</p>}<div className="sync-actions"><button className="button primary" disabled={busy} onClick={execute}>Confirmar {labels[preview.action]}</button><button className="button" disabled={busy} onClick={() => setPreview(null)}>Cancelar</button></div></div>}
    </div>}
    {busy && <p className="read-notice" role="status">Operación en curso…</p>}
    {error && <p className="catalog-error" role="alert">{error}</p>}
    {notice && <p className="read-notice" role="status">{notice}</p>}
  </section>
}
