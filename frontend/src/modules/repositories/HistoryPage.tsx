import { useEffect, useMemo, useState } from 'react'
import { GitBranch, GitCommit, GitMerge, RefreshCw, Search, Tag } from 'lucide-react'
import type { Catalog, Repository } from './CatalogPage'
import { buildCommitGraph } from './commitGraph'
import type { GraphRow } from './commitGraph'
import './history.css'

export type HistoryScope = 'head' | 'all'
export type HistoryLimit = 50 | 100 | 200
interface Reference { name: string; kind: 'local' | 'remote' | 'tag' }
interface HistoryCommit { hash: string; parents: string[]; author: string; date: string; subject: string; refs: Reference[] }
export interface HistoryData {
  branch: string; head: string | null; scope: HistoryScope; limit: HistoryLimit
  commits: HistoryCommit[]; has_more: boolean; shallow: boolean
}
const laneStep = 17
const rowHeight = 48
const colors = ['var(--accent)', 'var(--green)', '#b480ed', 'var(--amber)', '#dc759f', '#2b9eaa', '#e88659']
const x = (lane: number) => 13 + lane * laneStep
const color = (lane: number) => colors[lane % colors.length]

function GraphCell({ row, width, head }: { row: GraphRow; width: number; head: boolean }) {
  return <svg aria-hidden="true" width={width} height={rowHeight} className="history-graph-cell">
    {row.lines.map((line, i) => {
      const y1 = line.start === 'top' ? 0 : rowHeight / 2
      const y2 = line.end === 'middle' ? rowHeight / 2 : rowHeight
      const a = x(line.from), b = x(line.to)
      const d = a === b ? `M ${a} ${y1} L ${b} ${y2}` : `M ${a} ${y1} C ${a} ${(y1 + y2) / 2}, ${b} ${(y1 + y2) / 2}, ${b} ${y2}`
      return <path key={i} d={d} fill="none" stroke={color(line.lane)} strokeWidth="2" strokeDasharray={line.outside ? '4 3' : undefined}/>
    })}
    {head && <circle cx={x(row.lane)} cy={rowHeight / 2} r="8" fill="none" stroke={color(row.lane)} strokeWidth="1.5"/>}
    <circle cx={x(row.lane)} cy={rowHeight / 2} r="4.5" fill={color(row.lane)} stroke="var(--surface)" strokeWidth="1.2"/>
  </svg>
}
function referenceLabel(ref: Reference) {
  return ref.kind === 'local' ? 'Rama local' : ref.kind === 'remote' ? 'Rama remota' : 'Etiqueta'
}
function dateLabel(date: string) {
  const value = new Date(date)
  return Number.isNaN(value.getTime()) ? date : value.toLocaleDateString('es-AR', { day: '2-digit', month: 'short', year: 'numeric' })
}

export function HistoryPage({ repository, onCatalog }: { repository: Repository; onCatalog: (catalog: Catalog) => void }) {
  const [scope, setScope] = useState<HistoryScope>('all')
  const [limit, setLimit] = useState<HistoryLimit>(50)
  const [revision, setRevision] = useState(0)
  const [result, setResult] = useState<{ request: string; data?: HistoryData; error?: string } | null>(null)
  const [selectedHash, setSelectedHash] = useState('')
  const [search, setSearch] = useState('')
  const trusted = repository.trust_status === 'trusted'
  const request = `${repository.id}:${scope}:${limit}:${revision}`
  useEffect(() => {
    if (!trusted) return
    let active = true
    async function load() {
      try {
        const response = await window.pywebview?.api.get_repository_history?.(repository.id, scope, limit)
        if (!active) return
        if (!response?.ok || !response.data) throw new Error(response?.message ?? 'Historial no disponible.')
        setResult({ request, data: response.data })
      } catch (err) {
        if (!active) return
        setResult({ request, error: err instanceof Error ? err.message : 'No se pudo consultar el historial.' })
        try {
          const catalog = await window.pywebview?.api.get_repository_catalog?.()
          if (active && catalog?.ok && catalog.data) onCatalog(catalog.data)
        } catch { /* Preserve the original error. */ }
      }
    }
    void load()
    return () => { active = false }
  }, [repository.id, trusted, scope, limit, request, onCatalog])
  const current = result?.request === request ? result : null
  const history = current?.data
  const busy = trusted && !current
  const graph = useMemo(() => buildCommitGraph(history?.commits ?? []), [history])
  const graphWidth = Math.max(54, 26 + (graph.width - 1) * laneStep)
  const selected = history?.commits.find(c => c.hash === selectedHash) ?? history?.commits.find(c => c.hash === history.head) ?? history?.commits[0]
  const query = search.toLocaleLowerCase().trim()
  const matches = (c: HistoryCommit) => [c.hash, c.subject, c.author, ...c.refs.map(r => r.name)].some(value => value.toLocaleLowerCase().includes(query))
  const matchCount = history?.commits.filter(matches).length ?? 0
  const nextMatch = () => {
    const commits = history?.commits ?? []
    const index = commits.findIndex(c => c.hash === selected?.hash)
    const next = [...commits.slice(index + 1), ...commits.slice(0, index + 1)].find(matches)
    if (next) {
      setSelectedHash(next.hash)
      document.getElementById(`history-${next.hash}`)?.scrollIntoView({ block: 'nearest' })
    }
  }
  return <section className="panel standalone read-panel history-page">
    <div className="read-heading"><div><h3>Historial · {repository.name}</h3><p>Grafo de commits y referencias Git</p></div><button type="button" className="button" disabled={!trusted || busy} onClick={() => setRevision(n => n + 1)}><RefreshCw size={15}/> Actualizar</button></div>
    {!trusted ? <p className="read-notice">Autorizá el repositorio desde Resumen para consultar el historial.</p> : <>
      <div className="history-toolbar">
        <label>Alcance <select value={scope} onChange={e => setScope(e.target.value as HistoryScope)} disabled={busy}><option value="all">Todas las ramas y tags</option><option value="head">Rama activa</option></select></label>
        <label>Mostrar <select value={limit} onChange={e => setLimit(Number(e.target.value) as HistoryLimit)} disabled={busy}><option value={50}>50 commits</option><option value={100}>100 commits</option><option value={200}>200 commits</option></select></label>
        <label className="history-search"><Search size={15}/><input aria-label="Buscar commits" placeholder="Buscar commit, autor o referencia…" value={search} onChange={e => setSearch(e.target.value)} /></label>
        {query && <button type="button" className="button" disabled={!matchCount} onClick={nextMatch}>Siguiente · {matchCount}</button>}
      </div>
      {busy && <p role="status" className="read-notice">Consultando Git…</p>}
      {current?.error && <p role="alert" className="catalog-error read-notice">{current.error}</p>}
      {history && <>
        <div className="history-summary"><GitBranch size={15}/><strong>{history.branch}</strong><span>{history.commits.length} commits{history.has_more ? ' · hay más' : ''}</span><span>Remotos: último Fetch</span></div>
        {history.shallow && <p className="read-notice">Clon superficial: parte de los ancestros no está disponible localmente.</p>}
        {graph.tooWide && <p className="read-notice">Historial demasiado ancho para dibujar todas las conexiones. Se conserva la lista de commits.</p>}
        {history.commits.length ? <>
          <div className="history-scroll" aria-label="Historial de commits">
            <div className="history-table" style={{ minWidth: Math.max(600, graphWidth + 480), gridTemplateColumns: `${graphWidth}px minmax(200px, 1fr) 118px 105px 85px` }}>
              <div className="history-columns"><span>Grafo</span><span>Commit / Referencias</span><span>Autor</span><span>Fecha</span><span>Hash</span></div>
              {history.commits.map((c, i) => <button id={`history-${c.hash}`} key={c.hash} type="button" aria-pressed={selected?.hash === c.hash} className={`history-row ${selected?.hash === c.hash ? 'selected' : ''} ${query && !matches(c) ? 'unmatched' : ''}`} onClick={() => setSelectedHash(c.hash)}>
                {graph.rows[i] ? <GraphCell row={graph.rows[i]} width={graphWidth} head={c.hash === history.head}/> : <span className="history-fallback"><GitCommit size={15}/></span>}
                <span className="history-message"><strong title={c.subject}>{c.parents.length > 1 && <GitMerge size={13}/>} {c.subject || '(Sin asunto)'}</strong><span className="history-refs">{c.hash === history.head && <span className="history-ref head">HEAD</span>}{c.refs.map(r => <span className={`history-ref ${r.kind}`} key={`${r.kind}:${r.name}`} title={`${referenceLabel(r)}: ${r.name}`}>{r.kind === 'tag' ? <Tag size={11}/> : <GitBranch size={11}/>} {r.name}</span>)}</span></span>
                <span className="history-text" title={c.author}>{c.author}</span><span className="history-text" title={c.date}>{dateLabel(c.date)}</span><code className="history-hash" title={c.hash}>{c.hash.slice(0, 8)}</code>
              </button>)}
            </div>
          </div>
          <div className="history-legend"><span>● Commit</span><span>⊙ HEAD</span><span>Icono de unión: merge</span><span>Línea discontinua: padre fuera de la vista</span></div>
          {selected && <div className="history-details"><h4>Detalle del commit</h4><strong>{selected.subject || '(Sin asunto)'}</strong><dl><dt>Hash</dt><dd><code>{selected.hash}</code></dd><dt>Autor</dt><dd>{selected.author}</dd><dt>Fecha</dt><dd>{new Date(selected.date).toLocaleString('es-AR')}</dd><dt>Padres</dt><dd>{selected.parents.length ? selected.parents.map(parent => <div key={parent}>{history.commits.some(c => c.hash === parent) ? <button type="button" className="history-parent" onClick={() => { setSelectedHash(parent); document.getElementById(`history-${parent}`)?.scrollIntoView({ block: 'nearest' }) }}><code>{parent}</code></button> : <code>{parent} (fuera de la vista)</code>}</div>) : 'Ninguno visible'}</dd><dt>Referencias</dt><dd>{selected.refs.map(r => `${referenceLabel(r)}: ${r.name}`).join(' · ') || 'Sin referencias directas'}</dd></dl></div>}
          {history.has_more && limit < 200 && <div className="history-more"><button type="button" className="button" onClick={() => setLimit(limit === 50 ? 100 : 200)}>Mostrar más commits</button></div>}
          {history.has_more && limit === 200 && <p className="read-notice">Límite inicial de 200 commits por consulta.</p>}
        </> : <p className="read-notice">No hay commits para el alcance seleccionado.</p>}
      </>}
    </>}
  </section>
}
