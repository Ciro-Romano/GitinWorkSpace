import { notifyRepositoryResult } from '../notifications/notificationStore'
import { useEffect, useRef, useState } from 'react'
import { ArrowDown, ArrowUp, Plus, RefreshCw, Tag } from 'lucide-react'
import type { Repository } from './CatalogPage'

export type TagAction = 'create' | 'delete' | 'publish' | 'fetch'
interface Remote { name: string; url: string | null; supported: boolean }
interface GitTag { name: string; oid: string; kind: string; commit: string | null }
export interface TagState { head: string | null; tags: GitTag[]; remotes: Remote[] }
export interface TagPreview { action: TagAction; name: string; remote: Remote | null; commit: string; target: string | null; token: string }
const labels = { create: 'Crear etiqueta', delete: 'Eliminar etiqueta local', publish: 'Publicar etiqueta', fetch: 'Descargar etiquetas' }

export function TagsPage({ repository }: { repository: Repository }) {
  const [state, setState] = useState<TagState | null>(null)
  const [preview, setPreview] = useState<TagPreview | null>(null)
  const [name, setName] = useState('')
  const [commit, setCommit] = useState('')
  const [remote, setRemote] = useState('')
  const [query, setQuery] = useState('')
  const [busy, setBusy] = useState(false)
  const [stale, setStale] = useState(false)
  const [error, setError] = useState('')
  const [notice, setNotice] = useState('')
  const lock = useRef(false)
  const trusted = repository.trust_status === 'trusted'
  const api = window.pywebview?.api
  const remotes = state?.remotes.filter(r => r.supported) ?? []
  const selectedRemote = remotes.find(r => r.name === remote)?.name ?? remotes[0]?.name ?? ''

  useEffect(() => {
    if (!trusted) return
    let active = true
    async function load() {
      try {
        const result = await window.pywebview?.api.get_repository_tags?.(repository.id)
        if (!active) return
        if (!result?.ok || !result.data) throw new Error(result?.message ?? 'No se pudieron consultar las etiquetas.')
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
    catch (err) {
      setPreview(null); if (mutation) setStale(true)
      setError(err instanceof Error ? err.message : 'Resultado no confirmado. Actualizá las etiquetas.')
    } finally { lock.current = false; setBusy(false) }
  }
  function refresh() {
    void run(async () => {
      setPreview(null)
      const result = await api?.get_repository_tags?.(repository.id)
      if (!result?.ok || !result.data) throw new Error(result?.message ?? 'Consulta no disponible.')
      setState(result.data); setStale(false)
    }, true)
  }
  function review(action: TagAction, tagName = '') {
    void run(async () => {
      const targetRemote = action === 'publish' || action === 'fetch' ? selectedRemote : ''
      const result = await api?.preview_tag_operation?.(repository.id, action, tagName, targetRemote, action === 'create' ? commit.trim() : '')
      if (!result?.ok || !result.data) throw new Error(result?.message ?? 'No se pudo revisar la operación.')
      setPreview(result.data)
    })
  }
  function execute() {
    if (!preview) return
    const approved = preview
    void run(async () => {
      setPreview(null)
      const result = await notifyRepositoryResult(repository.id, labels[approved.action], repository.name, () => api?.execute_tag_operation?.(repository.id, approved.action, approved.name, approved.remote?.name ?? '', approved.commit, approved.token))
      if (!result?.ok || !result.data) throw new Error(result?.message ?? 'Resultado no confirmado. Actualizá las etiquetas.')
      setState(result.data); setStale(false)
      if (approved.action === 'create') { setName(''); setCommit('') }
      setNotice(`${labels[approved.action]}: operación completada.`)
    }, true)
  }
  const blocked = busy || stale || !!preview || !state
  const tags = state?.tags.filter(t => t.name.toLocaleLowerCase().includes(query.trim().toLocaleLowerCase())) ?? []
  if (!trusted) return <section className="panel standalone"><h3>Tags y versiones</h3><p>Autorizá el repositorio desde Resumen para consultar sus etiquetas.</p></section>
  return <section className="panel standalone branch-page">
    <div className="branch-header"><div><h3><Tag size={20}/> Tags y versiones</h3><p>{repository.name} · Marcá los commits importantes de tu proyecto.</p></div><button className="button" disabled={busy} onClick={refresh}><RefreshCw size={16}/> Actualizar</button></div>
    {state && <>
      <div className="branch-active"><div><small>Commit activo</small><strong>{state.head?.slice(0, 12) ?? 'Sin commit inicial'}</strong><span>{state.tags.length} etiquetas locales</span></div></div>
      <h4>Crear una versión</h4>
      <form className="branch-form" onSubmit={e => { e.preventDefault(); review('create', name.trim()) }}>
        <input aria-label="Nombre de etiqueta" placeholder="v0.1.0" value={name} disabled={blocked} onChange={e => setName(e.target.value)}/>
        <input aria-label="Hash completo de otro commit (opcional)" placeholder="Commit actual (o hash completo)" value={commit} disabled={blocked} onChange={e => setCommit(e.target.value)}/>
        <button className="button primary" disabled={blocked || !name.trim() || (!state.head && !commit.trim())}><Plus size={16}/> Crear etiqueta</button>
      </form><p>La etiqueta apunta a un commit existente; no modifica tus archivos ni crea un commit nuevo.</p>
      <div className="branch-form"><label htmlFor="tag-remote">Remoto</label><select id="tag-remote" className="tag-remote-select" disabled={blocked || !remotes.length} value={selectedRemote} onChange={e => setRemote(e.target.value)}>{!remotes.length && <option value="">Sin remoto admitido</option>}{remotes.map(r => <option key={r.name} value={r.name}>{r.name}</option>)}</select><button className="button" disabled={blocked || !selectedRemote} onClick={() => review('fetch')}><ArrowDown size={16}/> Descargar etiquetas</button></div>
      {!remotes.length && <p>Configurá un remoto HTTPS desde Remotos para publicar y descargar etiquetas.</p>}
      <input className="branch-search" aria-label="Buscar etiquetas" placeholder="Buscar etiquetas..." value={query} onChange={e => setQuery(e.target.value)}/>
      <h4>Etiquetas locales ({tags.length} de {state.tags.length})</h4>
      {tags.map(tag => <div className="branch-row" key={tag.name}><Tag size={17}/><div className="branch-name"><strong>{tag.name}</strong><span>{tag.commit?.slice(0, 12) ?? tag.oid.slice(0, 12)} · {tag.kind === 'tag' ? 'Anotada' : tag.kind === 'commit' ? 'Ligera' : 'Otro objeto'}</span></div><div className="branch-actions"><button className="button" disabled={blocked || !selectedRemote} onClick={() => review('publish', tag.name)}><ArrowUp size={15}/> Publicar</button><button className="button" disabled={blocked} onClick={() => review('delete', tag.name)}>Eliminar local</button></div></div>)}
      {!tags.length && <p>{state.tags.length ? 'No hay coincidencias.' : 'Todavía no hay etiquetas. Creá tu primera versión.'}</p>}
    </>}
    {preview && <div className="commit-review branch-review"><strong>{labels[preview.action]}{preview.name ? ` · ${preview.name}` : ''}</strong>{preview.target && <p>Objeto revisado: {preview.target}</p>}{preview.remote && <p>Remoto: {preview.remote.name} · {preview.remote.url}</p>}{preview.action === 'delete' && <p>Se eliminará únicamente la etiqueta local, no el commit ni la etiqueta del servidor.</p>}{preview.action === 'fetch' && <p>Se descargarán etiquetas sin sobrescribir ni eliminar las existentes.</p>}{preview.action === 'publish' && <p>Se publicará únicamente esta etiqueta, sin forzar cambios remotos.</p>}<div className="branch-actions"><button className="button primary" disabled={busy} onClick={execute}>Confirmar</button><button className="button" disabled={busy} onClick={() => setPreview(null)}>Cancelar</button></div></div>}
    {stale && <p className="read-notice">Actualizá el estado antes de continuar.</p>}{busy && <p role="status">Operación en curso…</p>}{error && <p className="catalog-error" role="alert">{error}</p>}{notice && <p className="read-notice" role="status">{notice}</p>}
  </section>
}
