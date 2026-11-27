import { IdentityEditor } from './IdentityEditor'
import { useRef, useState } from 'react'
import { Check, ChevronDown, FileCode, FileDiff, GitBranch, Minus, Plus, RefreshCw, Search } from 'lucide-react'
import { parseDiffLines } from './diffLines'
import { fileStatus } from './fileStatus'
import './changes.css'
import type { Catalog, Repository, RepositoryStatus } from './CatalogPage'

export interface DiffData { path: string; area: 'staged' | 'unstaged'; text: string }
export interface HistoryData {
  branch: string
  commits: { hash: string; author: string; date: string; subject: string }[]
  has_more: boolean
}
export interface CommitPreview { token: string; paths: string[]; branch: string; author_name: string; author_email: string }
export interface ReadResponse<T> { ok: boolean; data?: T; message?: string }

type Area = DiffData['area']
const conflicts = ['DD', 'AU', 'UD', 'UA', 'DU', 'AA', 'UU']

export function RepositoryReadPage({ repository, view, onCatalog }: {
  repository: Repository
  view: 'Cambios' | 'Historial'
  onCatalog: (catalog: Catalog) => void
}) {
  const [identityOpen, setIdentityOpen] = useState(false)
  const [status, setStatus] = useState<RepositoryStatus | null>(null)
  const [history, setHistory] = useState<HistoryData | null>(null)
  const [diff, setDiff] = useState<DiffData | null>(null)
  const [busy, setBusy] = useState(false)
  const [stale, setStale] = useState(false)
  const [error, setError] = useState('')
  const [selectedHash, setSelectedHash] = useState('')
  const [message, setMessage] = useState('')
  const [preview, setPreview] = useState<CommitPreview | null>(null)
  const [notice, setNotice] = useState('')
  const [description, setDescription] = useState('')
  const [filter, setFilter] = useState('')
  const [checked, setChecked] = useState<Record<string, boolean>>({})
  const [collapsed, setCollapsed] = useState<Record<Area, boolean>>({ staged: false, unstaged: false })
  const inFlight = useRef(false)
  const api = window.pywebview?.api
  const trusted = repository.trust_status === 'trusted'
  const commit = history?.commits.find(c => c.hash === selectedHash)
  const diffLines = diff ? parseDiffLines(diff.text) : []
  const fullMessage = [message.trim(), description.trim()].filter(Boolean).join('\n\n')

  async function run(action: () => Promise<void>, affectsStatus = false) {
    if (inFlight.current || !trusted) return
    inFlight.current = true
    setBusy(true)
    setError('')
    setNotice('')
    try { await action() }
    catch (err) {
      setPreview(null)
      if (affectsStatus) setStale(true)
      setError(err instanceof Error ? err.message : 'Error de consulta.')
      try {
        const catalog = await api?.get_repository_catalog?.()
        if (catalog?.ok && catalog.data) onCatalog(catalog.data)
      } catch { /* Preserve the original error. */ }
    } finally { inFlight.current = false; setBusy(false) }
  }

  function refresh() {
    void run(async () => {
      setPreview(null); setChecked({})
      if (view === 'Cambios') {
        const result = await api?.get_repository_status?.(repository.id)
        if (!result?.ok || !result.data) throw new Error(result?.message ?? 'Consulta no disponible.')
        setStatus(result.data); setStale(false); setDiff(null)
      } else {
        const result = await api?.get_repository_history?.(repository.id)
        if (!result?.ok || !result.data) throw new Error(result?.message ?? 'Historial no disponible.')
        setHistory(result.data)
      }
    }, true)
  }
  function showDiff(path: string, area: Area) {
    void run(async () => {
      setPreview(null)
      const result = await api?.get_repository_diff?.(repository.id, path, area)
      if (!result?.ok || !result.data) throw new Error(result?.message ?? 'Diferencia no disponible.')
      setDiff(result.data)
    })
  }

  function updateIndex(paths: string[], action: 'stage' | 'unstage') {
    void run(async () => {
      setPreview(null)
      let nextStatus: RepositoryStatus | null = null
      let completed = 0
      for (const path of paths) {
        try {
          const result = await api?.change_repository_index?.(repository.id, path, action)
          if (!result?.ok || !result.data) throw new Error(result?.message ?? 'Resultado no confirmado.')
          nextStatus = result.data
          completed += 1
        } catch (err) {
          throw new Error(`${completed} de ${paths.length} operaciones confirmadas. ${err instanceof Error ? err.message : 'Error.'} Actualizá antes de continuar.`, { cause: err })
        }
      }
      if (nextStatus) {
        setStatus(nextStatus)
        setStale(false)
        setChecked({})
        if (diff && paths.includes(diff.path)) {
          // Keep the viewer mounted; discard the now outdated selected diff.
          setDiff(null)
        }
      }
      setNotice(`${completed} ${action === 'stage' ? 'archivo(s) preparado(s)' : 'archivo(s) retirado(s) del índice'}.`)
    }, true)
  }
  function reviewCommit() {
    void run(async () => {
      setPreview(null)
      const identity = await api?.get_repository_identity?.(repository.id)
      if (!identity?.ok || !identity.data) throw new Error(identity?.message ?? 'Identidad no disponible.')
      if (!identity.data.ready) {
        setIdentityOpen(true)
        setNotice('Completá la identidad Git para continuar con el commit.')
        return
      }
      setIdentityOpen(false)
      const result = await api?.get_commit_preview?.(repository.id)
      if (!result?.ok || !result.data) throw new Error(result?.message ?? 'Confirmación no disponible.')
      if (!result.data.paths.length) throw new Error('No hay cambios preparados.')
      setPreview(result.data)
    })
  }
  function confirmCommit() {
    if (!preview) return
    const token = preview.token
    void run(async () => {
      setPreview(null)
      const result = await api?.commit_repository?.(repository.id, fullMessage, token)
      if (!result?.ok || !result.data) throw new Error(result?.message ?? 'Resultado no confirmado. Actualizá.')
      setStatus(result.data); setStale(false); setDiff(null); setMessage(''); setDescription(''); setChecked({}); setNotice('Commit local creado. Consultá Historial.')
    }, true)
  }
  const files = status?.files ?? []
  const hasConflict = files.some(f => conflicts.includes(f.code))
  const staged = files.filter(f => !conflicts.includes(f.code) && ![' ', '?', '!'].includes(f.code[0]))
  const unstaged = files.filter(f => conflicts.includes(f.code) || f.code[1] !== ' ' && f.code !== '!!')
  const writable = trusted && !identityOpen && !busy && !stale && !hasConflict && !!status && !!api?.change_repository_index
  const canCommit = writable && staged.length > 0 && !!message.trim() && fullMessage.length <= 4000 && !!api?.get_commit_preview && !!api?.commit_repository

  function renderGroup(area: Area, group: RepositoryStatus['files']) {
    const isStaged = area === 'staged'
    const action = isStaged ? 'unstage' : 'stage'
    const Icon = isStaged ? Minus : Plus
    const label = isStaged ? 'Preparados' : 'Sin preparar'
    const visible = group.filter(file => file.path.toLocaleLowerCase().includes(filter.toLocaleLowerCase().trim()))
    const selectable = visible.filter(file => !conflicts.includes(file.code))
    const keys = selectable.map(file => `${area}:${file.path}`)
    const selectedPaths = selectable.filter(file => checked[`${area}:${file.path}`]).map(file => file.path)
    const allChecked = keys.length > 0 && keys.every(key => checked[key])
    return <section className="change-group">
      <div className="change-group-header">
        <button type="button" className="change-group-toggle" aria-expanded={!collapsed[area]} onClick={() => setCollapsed(old => ({ ...old, [area]: !old[area] }))}><ChevronDown size={15} className={collapsed[area] ? 'is-collapsed' : ''} /><span>{label}</span><span className="change-count">{group.length}</span></button>
        <input type="checkbox" aria-label={`Seleccionar todos los archivos visibles ${label.toLowerCase()}`} title="Seleccionar archivos visibles" checked={allChecked} disabled={!writable || !keys.length} onChange={e => { const value = e.target.checked; setChecked(old => ({ ...old, ...Object.fromEntries(keys.map(key => [key, value])) })) }} />
        <button type="button" className="change-icon" title={`${isStaged ? 'Retirar' : 'Preparar'} seleccionados (${selectedPaths.length})`} aria-label={`${isStaged ? 'Retirar' : 'Preparar'} ${selectedPaths.length} archivos seleccionados`} disabled={!writable || !selectedPaths.length} onClick={() => updateIndex(selectedPaths, action)}><Icon size={16} /></button>
      </div>
      {!collapsed[area] && <div className="change-group-files">{visible.length ? visible.map(file => {
        const key = `${area}:${file.path}`
        const conflict = conflicts.includes(file.code)
        const noDiff = file.code === '??' || conflict
        const fileState = fileStatus(file.code, area)
        const parts = file.path.split('/')
        const name = parts.pop() ?? file.path
        const active = diff?.path === file.path && diff.area === area
        return <div className={`change-row ${active ? 'is-selected' : ''}`} key={key}>
          <input type="checkbox" aria-label={`Seleccionar ${file.path} (${label})`} disabled={!writable || conflict} checked={!!checked[key]} onChange={e => { const value = e.target.checked; setChecked(old => ({ ...old, [key]: value })) }} />
          <button type="button" className="change-file" title={file.path} disabled={busy || stale || noDiff} onClick={() => showDiff(file.path, area)} aria-pressed={active}><FileCode size={15} /><span><strong>{name}</strong><small>{noDiff ? (conflict ? 'Conflicto · vista no disponible' : 'Nuevo · vista no disponible') : parts.join('/') || 'Raíz del repositorio'}</small></span></button>
          <span className={`file-status ${fileState.tone}`} title={fileState.label}>{fileState.label}</span>
          <button type="button" className="change-icon" title={isStaged ? 'Retirar del índice' : 'Preparar archivo'} aria-label={`${isStaged ? 'Retirar' : 'Preparar'} ${file.path}`} disabled={!writable || conflict} onClick={() => updateIndex([file.path], action)}><Icon size={15} /></button>
        </div>
      }) : <p className="change-empty">{group.length ? 'Sin coincidencias' : 'Sin archivos'}</p>}</div>}
    </section>
  }

  return <section className={`panel standalone read-panel ${view === 'Cambios' ? 'changes-workbench' : ''}`}>
    <div className="read-heading"><div><h3>{view === 'Cambios' ? 'Commit' : view} · {repository.name}</h3><p>{repository.path}</p></div><button type="button" className="button primary" disabled={!trusted || busy} onClick={refresh}><RefreshCw size={15} />{busy ? 'Procesando…' : 'Actualizar'}</button></div>
    {!trusted && <p className="read-notice">Autorizá el repositorio desde Resumen para habilitar consultas.</p>}
    {view === 'Cambios' ? <div className="change-feedback" aria-live="polite" aria-atomic="true">
      {error ? <span role="alert" className="change-feedback-error">{error}{stale ? ' · Estado anterior: actualizá antes de continuar.' : ''}</span> : busy ? <span>Procesando…</span> : notice ? <span className="change-feedback-success"><Check size={15} />{notice}</span> : <span>{status ? 'Estado consultado' : 'Listo para consultar'}</span>}
    </div> : <>{notice && <p role="status" className="read-notice change-notice"><Check size={15} /> {notice}</p>}{error && <p role="alert" className="catalog-error read-notice">{error}</p>}</>}
    {trusted && !status && !history && !busy && <p className="read-notice">Presioná Actualizar para consultar Git.</p>}
    {trusted && status && <>
      <div className="change-summary"><GitBranch size={15} /><strong>{status.branch}</strong><span>{files.length} archivos con cambios{stale ? ' · Sin verificar' : ''}</span><span>Consulta local · sin submódulos</span></div>
      {hasConflict && <p role="alert" className="read-notice">Conflictos detectados. Las operaciones de escritura están bloqueadas.</p>}
      <div className="change-workspace">
        <div className="change-sidebar">
          <div className="change-list-toolbar"><strong>Archivos</strong><span>{files.length}</span></div>
          <label className="change-filter"><Search size={15} /><input aria-label="Filtrar archivos" placeholder="Filtrar archivos…" value={filter} onChange={e => setFilter(e.target.value)} /></label>
          <div className="change-file-scroll">{renderGroup('unstaged', unstaged)}{renderGroup('staged', staged)}</div>
          <div className="change-commit-form">
            <div className="change-list-toolbar"><strong>Crear commit</strong><span>{staged.length} preparados</span></div>
            <input aria-label="Mensaje del commit" placeholder="Mensaje del commit" value={message} maxLength={4000} disabled={busy} onChange={e => { setMessage(e.target.value); setPreview(null) }} />
            <textarea aria-label="Descripción opcional" placeholder="Descripción (opcional)" rows={2} value={description} maxLength={4000} disabled={busy} onChange={e => { setDescription(e.target.value); setPreview(null) }} />
            {fullMessage.length > 4000 && <small role="alert">Máximo: 4000 caracteres en total.</small>}
            <button type="button" className="button primary" disabled={!canCommit || identityOpen} onClick={reviewCommit}>Revisar commit · {staged.length}</button>
            <button type="button" className="button" disabled={busy || identityOpen} onClick={() => { setPreview(null); setIdentityOpen(true) }}>Identidad Git</button>
            {!staged.length && <small>Prepará archivos para habilitar el commit.</small>}
          </div>
        </div>
        <div className="change-editor">
          <div className="change-editor-header"><FileDiff size={17} /><strong title={diff?.path}>{identityOpen ? 'Identidad Git' : preview ? 'Revisión del commit' : diff?.path ?? 'Diferencias'}</strong>{diff && !preview && <span>{diff.area === 'staged' ? 'Preparado' : 'Sin preparar'}{stale ? ' · Sin verificar' : ''}</span>}</div>
          {identityOpen ? <div className="change-review"><IdentityEditor repository={repository} onClose={() => setIdentityOpen(false)} onSaved={() => { setIdentityOpen(false); setPreview(null); setNotice('Identidad guardada. Revisá el commit nuevamente.') }} /></div> : preview ? <div className="change-review"><h3>Confirmar commit en {preview.branch}</h3><p>Se incluirán únicamente los archivos del índice revisado.</p><p>Autor: {preview.author_name} ({preview.author_email})</p><ul>{preview.paths.map(path => <li key={path}><code>{path}</code></li>)}</ul><pre className="commit-message-preview">{fullMessage}</pre><div className="read-actions"><button type="button" className="button primary" disabled={!canCommit} onClick={confirmCommit}>Confirmar commit</button><button type="button" className="button" disabled={busy} onClick={() => setPreview(null)}>Cancelar</button></div></div> : diff ? <div className="change-diff-scroll" aria-label="Diferencia Git">{diff.text ? <table className="change-diff-table"><thead><tr><th>Ant.</th><th>Act.</th><th aria-label="Código">Código</th></tr></thead><tbody>{diffLines.slice(0, 5000).map((line, i) => <tr key={i} className={`diff-row-${line.kind}`}><td>{line.old ?? ''}</td><td>{line.next ?? ''}</td><td><code>{line.text || ' '}</code></td></tr>)}</tbody></table> : <p className="read-notice">Git no devolvió diferencias de contenido.</p>}{diffLines.length > 5000 && <p className="read-notice">Vista limitada a 5000 líneas.</p>}</div> : <div className="change-editor-empty"><FileDiff size={32} /><strong>{status.clean ? 'Directorio de trabajo limpio' : 'Seleccioná un archivo'}</strong><p>{status.clean ? 'No se detectaron cambios.' : 'Consultá sus diferencias en el panel de la derecha.'}</p></div>}
        </div>
      </div>
    </>}
    {trusted && history && <><p className="read-notice">Rama: <strong>{history.branch}</strong> · {history.commits.length} commits{history.has_more ? ' recientes (límite de 50)' : ''}</p>
      {history.commits.length === 0 ? <p className="read-notice">El repositorio todavía no tiene commits.</p> : <div className="read-history"><div>{history.commits.map(c => <button type="button" key={c.hash} className={`read-commit ${selectedHash === c.hash ? 'selected' : ''}`} onClick={() => setSelectedHash(c.hash)}><code>{c.hash.slice(0, 8)}</code><strong>{c.subject || '(Sin asunto)'}</strong><small>{c.author} · {c.date}</small></button>)}</div>{commit && <div className="read-notice"><h3>Commit seleccionado</h3><p>{commit.subject}</p><p><code>{commit.hash}</code></p><p>{commit.author} · {commit.date}</p></div>}</div>}
    </>}
  </section>
}
