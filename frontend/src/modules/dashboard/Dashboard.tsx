import { useEffect, useState } from 'react'
import { Activity, AlertCircle, ArrowDown, ArrowUp, Code2, FolderGit2, RefreshCw } from 'lucide-react'
import type { Catalog } from '../repositories/CatalogPage'
import { EmptyState } from '../../components/ui/EmptyState'
import './dashboard.css'

export interface DashboardSummary {
  branch: string
  upstream: string | null
  ahead: number | null
  behind: number | null
  files: number
  conflicts: number
}
export interface DashboardOperation {
  id: number
  repository_id: number
  repository_name: string
  operation_type: string
  status: string
  started_at: string
}
export interface DashboardResponse<T> { ok: boolean; data?: T; message?: string }
type Row = { summary?: DashboardSummary; error?: string }
type Snapshot = {
  catalog: Catalog
  revision: number
  rows: Record<number, Row>
  activity?: DashboardOperation[]
  activityError?: string
  complete: boolean
  finished?: string
}
const statusLabels: Record<string, string> = {
  succeeded: 'Correcta', failed: 'Fallida', pending: 'Pendiente', running: 'En curso',
  cancelled: 'Cancelada', rejected: 'Rechazada', interrupted: 'Interrumpida', indeterminate: 'Sin confirmar',
}
const operationLabels: Record<string, string> = {
  stage: 'Preparar archivo', unstage: 'Quitar de preparación', commit: 'Commit', fetch: 'Fetch',
  pull: 'Pull', push: 'Push', clone: 'Clonar', init: 'Crear repositorio', add_origin: 'Configurar remoto',
  branch_create: 'Crear rama', branch_switch: 'Cambiar rama', branch_rename: 'Renombrar rama',
  branch_delete: 'Eliminar rama', branch_merge: 'Integrar rama', tag_create: 'Crear tag',
  tag_delete: 'Eliminar tag', tag_publish: 'Publicar tag', tag_fetch: 'Descargar tags',
  stash_save: 'Guardar stash', stash_apply: 'Recuperar stash', stash_drop: 'Eliminar stash',
}

export function Dashboard({ catalog, connected, onSelect, onRepositories }: {
  catalog: Catalog | null; connected: boolean; onSelect: (id: number) => void; onRepositories: () => void
}) {
  const [revision, setRevision] = useState(0)
  const [snapshot, setSnapshot] = useState<Snapshot | null>(null)
  const [onlyAttention, setOnlyAttention] = useState(false)
  const current = snapshot?.catalog === catalog && snapshot?.revision === revision ? snapshot : null
  const rows = current?.rows ?? {}
  const repositories = catalog?.repositories ?? []
  const summaries = Object.values(rows).flatMap(row => row.summary ? [row.summary] : [])
  const tracked = summaries.filter(s => s.ahead !== null && s.behind !== null)
  const trusted = repositories.filter(r => r.trust_status === 'trusted').length
  const done = Object.keys(rows).length
  const loading = connected && !!catalog && !current?.complete

  useEffect(() => {
    if (!connected || !catalog) return
    const source = catalog
    let active = true
    async function load() {
      const api = window.pywebview?.api
      const next: Snapshot = { catalog: source, revision, rows: {}, complete: false }
      function publish() { if (active) setSnapshot({ ...next, rows: { ...next.rows } }) }
      try {
        const result = await api?.get_dashboard_activity?.()
        if (result?.ok && result.data) next.activity = result.data
        else next.activityError = result?.message ?? 'Actividad no disponible.'
      } catch { next.activityError = 'No se pudo consultar la actividad.' }
      publish()
      for (const repository of source.repositories) {
        if (!active) return
        if (repository.trust_status !== 'trusted') continue
        try {
          const result = await api?.get_dashboard_summary?.(repository.id)
          next.rows[repository.id] = result?.ok && result.data ? { summary: result.data }
            : { error: result?.message ?? 'Estado no disponible.' }
        } catch { next.rows[repository.id] = { error: 'No se pudo consultar Git.' } }
        publish()
      }
      next.complete = true
      next.finished = new Date().toLocaleTimeString('es-AR', { hour: '2-digit', minute: '2-digit' })
      publish()
    }
    void load()
    return () => { active = false }
  }, [catalog, connected, revision])

  const counts = [
    { title: 'Repositorios', icon: FolderGit2, value: catalog ? repositories.length : '—', detail: `${trusted} autorizados`, tone: 'blue' },
    { title: 'Archivos con cambios', icon: Code2, value: summaries.length ? summaries.reduce((n, s) => n + s.files, 0) : '—', detail: `${summaries.length} repositorios consultados`, tone: 'blue' },
    { title: 'Commits adelantados', icon: ArrowUp, value: tracked.length ? tracked.reduce((n, s) => n + (s.ahead ?? 0), 0) : '—', detail: `${tracked.length} con seguimiento conocido`, tone: 'green' },
    { title: 'Commits atrasados', icon: ArrowDown, value: tracked.length ? tracked.reduce((n, s) => n + (s.behind ?? 0), 0) : '—', detail: `${tracked.length} con seguimiento conocido`, tone: 'blue' },
    { title: 'Archivos en conflicto', icon: AlertCircle, value: summaries.length ? summaries.reduce((n, s) => n + s.conflicts, 0) : '—', detail: `${summaries.length} repositorios consultados`, tone: 'amber' },
  ]
  const shown = repositories.filter(r => {
    const s = rows[r.id]?.summary
    return !onlyAttention || !s || s.files > 0 || s.conflicts > 0 || s.ahead === null || (s.ahead ?? 0) > 0 || (s.behind ?? 0) > 0
  })
  return (
    <div className="dashboard-page">
      <div className="section-intro"><div><h2>Resumen del espacio de trabajo</h2><p>Estado local de {catalog?.workspace.name ?? 'tu workspace'}. Sin consultas de red.</p></div><button type="button" className="button" disabled={!connected || !catalog || loading} onClick={() => setRevision(n => n + 1)}><RefreshCw size={16} /> Actualizar</button></div>
      <div className="metrics-grid dashboard-metrics">
        {counts.map(({ title, icon: Icon, value, detail, tone }) => <article className="metric-card" key={title}><div className={`metric-icon ${tone}`}><Icon size={22} aria-hidden="true" /></div><div><h3>{title}</h3><strong>{value}</strong><p>{detail}</p></div></article>)}
      </div>
      <p className="dashboard-coverage" role="status">{loading ? `Consultando ${done} de ${trusted} repositorios autorizados…` : current?.finished ? `Actualizado a las ${current.finished} · ${summaries.length} de ${repositories.length} repositorios con datos` : 'Esperando catálogo local.'} · Los totales excluyen estados desconocidos. Los commits se comparan con la referencia de seguimiento local (upstream), no con el servidor en vivo. No se incluyen submódulos.</p>
      <section className="panel dashboard-repositories">
        <div className="dashboard-panel-title"><h3><FolderGit2 size={18} /> Repositorios</h3><label><input type="checkbox" checked={onlyAttention} onChange={e => setOnlyAttention(e.target.checked)} /> Solo requieren atención</label></div>
        {!repositories.length ? <EmptyState icon={FolderGit2} title={catalog ? 'Sin repositorios registrados' : 'Catálogo no disponible'} description="Registrá, creá o cloná un repositorio para comenzar." /> : !shown.length ? <p className="dashboard-empty">No hay repositorios que requieran atención.</p> : <div className="dashboard-table-wrap"><table className="dashboard-table"><thead><tr><th>Repositorio / rama</th><th>Archivos</th><th>Adelantados</th><th>Atrasados</th><th>Estado</th></tr></thead><tbody>{shown.map(r => {
          const row = rows[r.id]
          const s = row?.summary
          const status = r.trust_status === 'pending' ? 'Sin autorizar' : r.trust_status === 'restricted' ? 'Restringido' : row?.error ? 'Sin datos' : !s ? 'Pendiente' : s.conflicts ? 'Conflictos' : s.files ? 'Con cambios' : s.ahead === null ? 'Sin seguimiento' : s.ahead || s.behind ? 'Por sincronizar' : 'Al día (local)'
          return <tr key={r.id}><td><button type="button" className="dashboard-link" onClick={() => onSelect(r.id)}>{r.name}</button><small>{s?.branch ?? r.path}{s?.upstream ? ` · ${s.upstream}` : ''}</small></td><td>{s?.files ?? '—'}</td><td>{s?.ahead ?? '—'}</td><td>{s?.behind ?? '—'}</td><td><span className={`dashboard-state ${s?.conflicts || row?.error ? 'attention' : ''}`}>{status}</span>{row?.error && <small>{row.error}</small>}{s && s.conflicts > 0 && <small>{s.conflicts} en conflicto</small>}</td></tr>
        })}</tbody></table></div>}
        <div className="dashboard-footer"><button type="button" className="button" onClick={onRepositories}>Administrar repositorios</button></div>
      </section>
      <section className="panel dashboard-activity"><div className="dashboard-panel-title"><h3><Activity size={18} /> Actividad reciente</h3><span className="muted-tag">Últimas 12 operaciones</span></div>
        {current?.activityError ? <p className="dashboard-empty" role="alert">{current.activityError}</p> : !current?.activity ? <p className="dashboard-empty">{loading ? 'Consultando actividad…' : 'Actividad no disponible.'}</p> : !current.activity.length ? <EmptyState icon={Activity} title="Sin actividad registrada" description="Las operaciones registradas por GitinWorkSpace aparecerán aquí." /> : <div className="dashboard-table-wrap"><table className="dashboard-table"><thead><tr><th>Operación</th><th>Repositorio</th><th>Estado</th><th>Fecha</th></tr></thead><tbody>{current.activity.map(op => <tr key={op.id}><td>{operationLabels[op.operation_type] ?? op.operation_type}</td><td><button type="button" className="dashboard-link" onClick={() => onSelect(op.repository_id)}>{op.repository_name}</button></td><td>{statusLabels[op.status] ?? op.status}</td><td>{new Date(op.started_at).toLocaleString('es-AR', { dateStyle: 'short', timeStyle: 'short' })}</td></tr>)}</tbody></table></div>}
      </section>
    </div>
  )
}
