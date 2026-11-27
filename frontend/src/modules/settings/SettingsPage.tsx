import { IdentityEditor } from '../repositories/IdentityEditor'
import type { Repository } from '../repositories/CatalogPage'
import { Monitor, Moon, Sun } from 'lucide-react'
import type { Theme } from '../../app/navigation'
import type { GitInfo } from '../../services/bridge/useAppInfo'

const themes = [
  { id: 'dark', label: 'Oscuro', icon: Moon },
  { id: 'light', label: 'Claro', icon: Sun },
  { id: 'system', label: 'Sistema', icon: Monitor },
] as const

interface Props { theme: Theme; onTheme: (theme: Theme) => void; compact: boolean; onCompact: (value: boolean) => void; git: GitInfo | null; repository?: Repository }

export function SettingsPage({ theme, onTheme, compact, onCompact, git, repository }: Props) {
  return (
    <section className="panel settings-panel">
      <h3>Apariencia</h3>
      <div className="setting-row"><div><strong>Tema visual</strong><p>Seleccioná el aspecto de la aplicación.</p></div><div className="theme-options" role="group" aria-label="Tema visual">
        {themes.map(({ id, label, icon: Icon }) => <button key={id} type="button" className={`button ${theme === id ? 'selected' : ''}`} aria-pressed={theme === id} onClick={() => onTheme(id)}><Icon size={16} />{label}</button>)}
      </div></div>
      <label className="setting-row"><div><strong>Barra lateral compacta</strong><p>Mostrar únicamente los iconos de navegación.</p></div><input type="checkbox" checked={compact} onChange={event => onCompact(event.target.checked)} /></label>
      <h3>Git</h3>
      <div className="setting-row"><div><strong>Instalación de Git</strong><p style={{ overflowWrap: 'anywhere' }}>{git?.path ?? 'Sin ruta detectada'}</p></div><span>{git?.status === 'available' ? git.version : git?.status === 'not_found' ? 'No encontrado' : git?.status === 'error' ? 'Error de detección' : 'Consultando…'}</span></div>
      <h3>Identidad Git</h3>
      {repository ? <IdentityEditor key={`${repository.id}:${repository.trust_status}`} repository={repository} /> : <p className="settings-note">Seleccioná un repositorio para configurar su identidad.</p>}
      <p className="settings-note">Los ajustes de apariencia se aplican durante esta sesión. La persistencia en SQLite se incorporará con el módulo de configuración.</p>
    </section>
  )
}
