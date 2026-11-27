import { editorLabels, type Editor, type InterfacePreferences } from './preferences'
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

interface Props { editor: Editor; onEditor: (value: Editor) => void; theme: Theme; onTheme: (theme: Theme) => void; compact: boolean; onCompact: (value: boolean) => void; density: InterfacePreferences['density']; onDensity: (value: InterfacePreferences['density']) => void; operationsOpen: boolean; onOperationsOpen: (value: boolean) => void; disabled: boolean; git: GitInfo | null; repository?: Repository }

export function SettingsPage({ editor, onEditor, theme, onTheme, compact, onCompact, density, onDensity, operationsOpen, onOperationsOpen, disabled, git, repository }: Props) {
  return (
    <section className="panel settings-panel">
      <h3>Apariencia</h3>
      <div className="setting-row"><div><strong>Tema visual</strong><p>Seleccioná el aspecto de la aplicación.</p></div><div className="theme-options" role="group" aria-label="Tema visual">
        {themes.map(({ id, label, icon: Icon }) => <button key={id} type="button" className={`button ${theme === id ? 'selected' : ''}`} disabled={disabled} aria-pressed={theme === id} onClick={() => onTheme(id)}><Icon size={16} />{label}</button>)}
      </div></div>
      <label className="setting-row"><div><strong>Barra lateral compacta</strong><p>Mostrar únicamente los iconos de navegación.</p></div><input type="checkbox" disabled={disabled} checked={compact} onChange={event => onCompact(event.target.checked)} /></label>
      <div className="setting-row"><div><strong>Densidad visual</strong><p>Reducí el espacio entre filas y controles.</p></div><div className="theme-options" role="group" aria-label="Densidad visual">{(['normal', 'compact'] as const).map(value => <button key={value} type="button" className={`button ${density === value ? 'selected' : ''}`} disabled={disabled} aria-pressed={density === value} onClick={() => onDensity(value)}>{value === 'normal' ? 'Normal' : 'Compacta'}</button>)}</div></div>
      <label className="setting-row"><div><strong>Panel de operaciones</strong><p>Recordar si el panel inferior está expandido.</p></div><input type="checkbox" disabled={disabled} checked={operationsOpen} onChange={event => onOperationsOpen(event.target.checked)} /></label>
      <p className="settings-note">Las preferencias se guardan automáticamente en este equipo. Se recuerda el último repositorio de cada espacio de trabajo.</p>
      <h3>Herramientas externas</h3>
      <label className="setting-row"><div><strong>Editor predeterminado</strong><p>Se utiliza al abrir un repositorio. Debe estar instalado en Windows.</p></div><select className="button" value={editor} disabled={disabled} onChange={event => { const value = event.target.value; if (value === 'vscode' || value === 'vscode_insiders' || value === 'vscodium') onEditor(value) }}>{(Object.keys(editorLabels) as Editor[]).map(value => <option key={value} value={value}>{editorLabels[value]}</option>)}</select></label>
      <p className="settings-note">Las herramientas externas funcionan fuera de los controles de GitinWorkSpace. Abrí únicamente proyectos de confianza.</p>
      <h3>Git</h3>
      <div className="setting-row"><div><strong>Instalación de Git</strong><p style={{ overflowWrap: 'anywhere' }}>{git?.path ?? 'Sin ruta detectada'}</p></div><span>{git?.status === 'available' ? git.version : git?.status === 'not_found' ? 'No encontrado' : git?.status === 'error' ? 'Error de detección' : 'Consultando…'}</span></div>
      <h3>Identidad Git</h3>
      {repository ? <IdentityEditor key={`${repository.id}:${repository.trust_status}`} repository={repository} /> : <p className="settings-note">Seleccioná un repositorio para configurar su identidad.</p>}
    </section>
  )
}
