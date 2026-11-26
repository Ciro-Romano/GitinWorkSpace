import { Activity, AlertCircle, ArrowUp, Code2, FolderGit2, GitCommitHorizontal } from 'lucide-react'
import { EmptyState } from '../../components/ui/EmptyState'

const metrics = [
  { title: 'Repositorios', icon: FolderGit2, detail: 'Repositorios registrados', tone: 'blue' },
  { title: 'Cambios pendientes', icon: Code2, detail: 'Sin consulta de Git', tone: 'blue' },
  { title: 'Commits por publicar', icon: ArrowUp, detail: 'Sin información de upstream', tone: 'green' },
  { title: 'Conflictos', icon: AlertCircle, detail: 'Estado desconocido', tone: 'amber' },
] as const

export function Dashboard({ repositoryCount }: { repositoryCount?: number }) {
  return (
    <>
      <div className="section-intro"><div><h2>Resumen del espacio de trabajo</h2><p>Supervisión de repositorios y actividad de desarrollo.</p></div><span className="muted-tag">Vista inicial</span></div>
      <div className="metrics-grid">
        {metrics.map(({ title, icon: Icon, detail, tone }) => (
          <article className="metric-card" key={title}>
            <div className={`metric-icon ${tone}`}><Icon size={24} aria-hidden="true" /></div>
            <div><h3>{title}</h3><strong>{title === 'Repositorios' ? (repositoryCount ?? '—') : '—'}</strong><p>{detail}</p></div>
          </article>
        ))}
      </div>
      <div className="dashboard-grid">
        <section className="panel activity-panel"><h3><Activity size={18} /> Actividad reciente</h3><EmptyState icon={Activity} title="Actividad aún no disponible" description="Las operaciones reales aparecerán cuando se habilite el motor Git." /></section>
        <section className="panel"><h3><AlertCircle size={18} /> Repositorios que requieren atención</h3><EmptyState icon={FolderGit2} title="Sin información del catálogo" description="La consulta de estados Git aún no está habilitada." /></section>
        <section className="panel"><h3><GitCommitHorizontal size={18} /> Historial reciente</h3><EmptyState icon={GitCommitHorizontal} title="Sin repositorio seleccionado" description="El historial real estará disponible en F05." /></section>
      </div>
    </>
  )
}
