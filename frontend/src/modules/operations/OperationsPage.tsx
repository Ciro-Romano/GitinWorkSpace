import { useEffect, useState } from 'react'
import { Activity, RefreshCw } from 'lucide-react'
import { createQueryScheduler } from './queryScheduler'
import './operations.css'

export interface Operation {
  id: number
  repository_id: number | null
  repository_name: string | null
  operation_type: string
  status: string
  started_at: string
  finished_at: string | null
  duration_ms: number | null
  exit_code: number | null
}
export interface OperationPage { items: Operation[]; next_before: number | null }
export interface OperationResponse { ok: boolean; data?: OperationPage; message?: string }
const statuses: Record<string, string> = {
  pending: 'Pendiente', running: 'En curso (registrada)', succeeded: 'Correcta',
  failed: 'Fallida', cancelled: 'Cancelada', rejected: 'Rechazada',
  interrupted: 'Interrumpida', indeterminate: 'Sin confirmar',
}
const actions: Record<string, string> = {
  stage: 'Preparar archivo', unstage: 'Quitar de preparación', commit: 'Commit',
  fetch: 'Fetch', pull: 'Pull', push: 'Push', clone: 'Clonar', init: 'Crear repositorio',
  identity: 'Configurar identidad', remote_add: 'Configurar remoto',
  branch_create: 'Crear rama', branch_switch: 'Cambiar rama', branch_rename: 'Renombrar rama',
  branch_delete: 'Eliminar rama', branch_merge: 'Integrar rama', tag_create: 'Crear tag',
  tag_delete: 'Eliminar tag', tag_publish: 'Publicar tag', tag_fetch: 'Descargar tags',
  stash_save: 'Guardar stash', stash_apply: 'Recuperar stash', stash_drop: 'Eliminar stash',
}
function date(value: string | null) {
  if (!value) return '—'
  const parsed = new Date(value)
  return Number.isNaN(parsed.getTime()) ? '—' : parsed.toLocaleString('es-AR')
}
function duration(row: Operation) {
  if (row.duration_ms !== null) return `${(row.duration_ms / 1000).toFixed(2)} s`
  if (!row.finished_at) return '—'
  const ms = Date.parse(row.finished_at) - Date.parse(row.started_at)
  return Number.isFinite(ms) && ms >= 0 ? `${(ms / 1000).toFixed(2)} s` : '—'
}
function OperationRows({ items, compact = false }: { items: Operation[]; compact?: boolean }) {
  if (!items.length) return <p className="operation-empty">No hay operaciones registradas para esta consulta.</p>
  return <div className="operation-table-wrap"><table className="operation-table">
    <thead><tr><th>Operación</th><th>Repositorio</th><th>Resultado</th><th>Inicio</th>{!compact && <><th>Fin</th><th>Duración</th><th>Código de salida</th></>}</tr></thead>
    <tbody>{items.map(row => <tr key={row.id}><td>{actions[row.operation_type] ?? row.operation_type}{!compact && <small>#{row.id}</small>}</td><td>{row.repository_name ?? 'Sin repositorio'}</td><td><span className={`operation-state ${row.status}`}>{statuses[row.status] ?? row.status}</span></td><td>{date(row.started_at)}</td>{!compact && <><td>{date(row.finished_at)}</td><td>{duration(row)}</td><td>{row.exit_code ?? '—'}</td></>}</tr>)}</tbody>
  </table></div>
}
function useOperations(connected: boolean, status: string, query: string, before: number, limit: number, revision: number, poll: boolean) {
  const key = JSON.stringify([status, query, before, limit, revision])
  const [result, setResult] = useState<{ key: string; data?: OperationPage; error?: string } | null>(null)
  useEffect(() => {
    if (!connected) return
    let active = true
    async function load() {
      try {
        const response = await window.pywebview?.api.get_operations?.(status, query, before, limit)
        if (active) {
          const next = response?.ok && response.data ? { key, data: response.data } : { key, error: response?.message ?? 'Historial no disponible.' }
          setResult(previous => JSON.stringify(previous) === JSON.stringify(next) ? previous : next)
        }
      } catch {
        if (active) setResult(previous => previous?.key === key && previous.error === 'No se pudo consultar el historial.' ? previous : { key, error: 'No se pudo consultar el historial.' })
      }
    }
    // Debounce search; poll only while the document is visible, after each response.
    const scheduler = createQueryScheduler(load, () => !poll || !document.hidden, poll ? 0 : 300, poll ? 5000 : null)
    if (poll) document.addEventListener('visibilitychange', scheduler.visibilityChanged)
    return () => {
      active = false
      scheduler.dispose()
      if (poll) document.removeEventListener('visibilitychange', scheduler.visibilityChanged)
    }
  }, [connected, status, query, before, limit, key, poll])
  return connected && result?.key === key ? result : null
}
export function OperationsPage({ connected }: { connected: boolean }) {
  const [status, setStatus] = useState('')
  const [query, setQuery] = useState('')
  const [cursor, setCursor] = useState(0)
  const [previous, setPrevious] = useState<number[]>([])
  const [revision, setRevision] = useState(0)
  const result = useOperations(connected, status, query, cursor, 50, revision, false)
  const reset = () => { setCursor(0); setPrevious([]) }
  return <section className="operations-page">
    <div className="section-intro"><div><h2>Historial de operaciones</h2><p>Actividad registrada de todos los espacios de trabajo.</p></div><button type="button" className="button" onClick={() => { reset(); setRevision(n => n + 1) }}><RefreshCw size={16} />Actualizar</button></div>
    <div className="panel operation-filter"><label>Buscar repositorio o tipo de operación<input value={query} maxLength={200} placeholder="Ej. GitinWorkSpace, commit" onChange={e => { setQuery(e.target.value); reset() }} /></label><label>Resultado<select value={status} onChange={e => { setStatus(e.target.value); reset() }}><option value="">Todos</option>{Object.entries(statuses).map(([value, label]) => <option key={value} value={value}>{label}</option>)}</select></label></div>
    <div className="panel">{!connected ? <p className="operation-empty">Backend no conectado.</p> : !result ? <p className="operation-empty" role="status">Consultando operaciones…</p> : result.error ? <p className="operation-empty" role="alert">{result.error}</p> : result.data && <OperationRows items={result.data.items} />}</div>
    <div className="operation-pagination"><span>Página {previous.length + 1} · hasta 50 registros</span><button className="button" disabled={!previous.length} onClick={() => { setCursor(previous[previous.length - 1]); setPrevious(previous.slice(0, -1)) }}>Anterior</button><button className="button" disabled={result?.data?.next_before == null} onClick={() => { const next = result?.data?.next_before; if (next != null) { setPrevious([...previous, cursor]); setCursor(next) } }}>Siguiente</button></div>
    <p className="operation-note">Se muestran los estados registrados, no procesos en vivo. Una operación en curso podría haber quedado sin cierre tras una interrupción. No se muestran comandos, argumentos ni salida de Git.</p>
  </section>
}
export function RecentOperations({ connected, onOpen }: { connected: boolean; onOpen: () => void }) {
  const result = useOperations(connected, '', '', 0, 5, 0, true)
  return <div className="recent-operations"><div className="recent-operations-heading"><span><Activity size={14} />Últimas operaciones · todos los espacios</span><button className="button" onClick={onOpen}>Ver historial</button></div>{!connected ? <p>Backend no conectado.</p> : !result ? <p>Consultando…</p> : result.error ? <p role="alert">{result.error}</p> : result.data && <OperationRows items={result.data.items} compact />}</div>
}
