import { notifyRepositoryResult } from '../notifications/notificationStore'
import { useEffect, useRef, useState } from 'react'
import { GitBranch, GitMerge, Plus, RefreshCw } from 'lucide-react'
import type { Repository } from './CatalogPage'

export type BranchAction = 'create' | 'switch' | 'rename' | 'delete' | 'merge'
interface Branch { name: string; oid: string; upstream: string | null }
export interface BranchState { current: string; head: string | null; clean: boolean; conflicts: boolean; local: Branch[]; remote: Branch[] }
export interface BranchPreview { action: BranchAction; name: string; new_name: string; current: string; head: string; target: string; token: string }
const labels = { create: 'Crear rama', switch: 'Cambiar de rama', rename: 'Renombrar', delete: 'Eliminar rama', merge: 'Integrar rama' }

export function BranchesPage({ repository, onPublish }: { repository: Repository; onPublish: () => void }) {
  const [state, setState] = useState<BranchState | null>(null)
  const [preview, setPreview] = useState<BranchPreview | null>(null)
  const [name, setName] = useState('')
  const [rename, setRename] = useState<Branch | null>(null)
  const [newName, setNewName] = useState('')
  const [search, setSearch] = useState('')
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
        const result = await window.pywebview?.api.get_repository_branches?.(repository.id)
        if (!active) return
        if (!result?.ok || !result.data) throw new Error(result?.message ?? 'No se pudieron consultar las ramas.')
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
      setError(err instanceof Error ? err.message : 'Resultado no confirmado. Actualizá las ramas.')
    } finally { lock.current = false; setBusy(false) }
  }
  function refresh() {
    void run(async () => {
      setPreview(null); setRename(null)
      const result = await api?.get_repository_branches?.(repository.id)
      if (!result?.ok || !result.data) throw new Error(result?.message ?? 'Consulta no disponible.')
      setState(result.data); setStale(false)
    }, true)
  }
  function review(action: BranchAction, branch: string, destination = '') {
    void run(async () => {
      const result = await api?.preview_branch_operation?.(repository.id, action, branch, destination)
      if (!result?.ok || !result.data) throw new Error(result?.message ?? 'No se pudo revisar la operación.')
      setPreview(result.data)
    })
  }
  function execute() {
    if (!preview) return
    const approved = preview
    void run(async () => {
      setPreview(null)
      const result = await notifyRepositoryResult(repository.id, labels[approved.action], repository.name, () => api?.execute_branch_operation?.(repository.id, approved.action, approved.name, approved.new_name, approved.token))
      if (!result?.ok || !result.data) throw new Error(result?.message ?? 'Resultado no confirmado. Actualizá las ramas.')
      setState(result.data); setStale(false); setRename(null); setNewName(''); setName('')
      setNotice('Operación completada. Rama activa: ' + result.data.current)
    }, true)
  }
  const blocked = busy || stale || !!preview || !state?.clean || !state.head
  const matches = (branch: Branch) => branch.name.toLocaleLowerCase().includes(search.toLocaleLowerCase().trim())
  if (!trusted) return <section className="panel standalone"><h3>Ramas</h3><p>Autorizá el repositorio desde Resumen para consultar sus ramas.</p></section>
  return <section className="panel standalone branch-page">
    <div className="branch-header"><div><h3><GitBranch size={20}/> Ramas</h3><p>{repository.name} · Administrá líneas de desarrollo independientes.</p></div><button className="button" disabled={busy} onClick={refresh}><RefreshCw size={16}/> Actualizar</button></div>
    {state && <>
      <div className="branch-active"><div><small>Rama activa</small><strong>{state.current}</strong><span>{state.head?.slice(0, 10) ?? 'Sin commit inicial'}</span></div><button className="button" disabled={busy || stale || !!preview || !state.head} onClick={onPublish}>Publicar rama activa</button></div>
      {!state.clean && <p className="read-notice">{state.conflicts ? 'Hay conflictos pendientes.' : 'Hay cambios locales sin confirmar.'} Completá un commit antes de administrar ramas.</p>}
      {stale && <p className="read-notice">Actualizá el estado antes de continuar.</p>}
      <form className="branch-form" onSubmit={e => { e.preventDefault(); review('create', name.trim()) }}><input aria-label="Nombre de nueva rama" placeholder="feature/nueva-funcion" value={name} disabled={blocked} onChange={e => setName(e.target.value)}/><button className="button primary" disabled={blocked || !name.trim()}><Plus size={16}/> Crear rama</button></form>
      <input className="branch-search" aria-label="Buscar ramas" placeholder="Buscar ramas..." value={search} onChange={e => setSearch(e.target.value)}/>
      <h4>Locales ({state.local.length})</h4>
      {state.local.filter(matches).map(branch => <div className="branch-row" key={branch.name}><GitBranch size={17}/><div className="branch-name"><strong>{branch.name}{branch.name === state.current && <small> · Activa</small>}</strong><span>{branch.oid.slice(0, 10)}{branch.upstream ? ` · ${branch.upstream.replace('refs/remotes/', '')}` : ' · Sin upstream'}</span></div><div className="branch-actions"><button className="button" disabled={blocked || branch.name === state.current} onClick={() => review('switch', branch.name)}>Cambiar</button><button className="button" disabled={blocked || branch.name === state.current} onClick={() => review('merge', branch.name)} title="Integrar esta rama en la activa mediante fast-forward"><GitMerge size={15}/> Integrar</button><button className="button" disabled={blocked} onClick={() => { setRename(branch); setNewName(branch.name) }}>Renombrar</button><button className="button" disabled={blocked || branch.name === state.current || ['main', 'master'].includes(branch.name.toLowerCase())} onClick={() => review('delete', branch.name)}>Eliminar</button></div></div>)}
      {state.local.filter(matches).length === 0 && <p>No hay ramas locales que coincidan.</p>}
      {rename && <form className="branch-form" onSubmit={e => { e.preventDefault(); review('rename', rename.name, newName.trim()) }}><label>Renombrar {rename.name}</label><input aria-label="Nuevo nombre" value={newName} disabled={blocked} onChange={e => setNewName(e.target.value)}/><button className="button primary" disabled={blocked || !newName.trim() || newName.trim() === rename.name}>Revisar</button><button type="button" className="button" disabled={busy || !!preview} onClick={() => setRename(null)}>Cancelar</button></form>}
      <h4>Remotas ({state.remote.length})</h4><p>Referencias obtenidas en el último Fetch. No se eliminan ramas del servidor desde esta pantalla.</p>
      {state.remote.filter(matches).map(branch => <div className="branch-row" key={branch.name}><GitBranch size={17}/><div className="branch-name"><strong>{branch.name}</strong><span>{branch.oid.slice(0, 10)}</span></div></div>)}
      {state.remote.filter(matches).length === 0 && <p>No hay referencias remotas que coincidan.</p>}
    </>}
    {preview && <div className="commit-review branch-review"><strong>{labels[preview.action]}</strong><p>{preview.action === 'merge' ? `${preview.name} → ${preview.current} (solo fast-forward)` : preview.action === 'rename' ? `${preview.name} → ${preview.new_name}` : preview.name}</p><p>Rama activa: {preview.current} · Commit: {preview.target.slice(0, 10)}</p>{preview.action === 'delete' && <p>Se eliminará únicamente la referencia local, sin forzar.</p>}<div className="branch-actions"><button className="button primary" disabled={busy} onClick={execute}>Confirmar</button><button className="button" disabled={busy} onClick={() => setPreview(null)}>Cancelar</button></div></div>}
    {busy && <p role="status">Operación en curso…</p>}{error && <p className="catalog-error" role="alert">{error}</p>}{notice && <p className="read-notice" role="status">{notice}</p>}
  </section>
}
