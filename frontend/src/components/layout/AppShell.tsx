import { createPreferenceQueue, defaultPreferences, editorLabels, savedSelection, type ExternalTool, type InterfacePreferences } from '../../modules/settings/preferences'
import { RepositoryTaskGate } from '../../modules/notifications/RepositoryTaskGate'
import { NotificationCenter } from '../../modules/notifications/NotificationCenter'
import { notifyResult, notificationStore } from '../../modules/notifications/notificationStore'
import { WorkspacePage } from '../../modules/workspaces/WorkspacePage'
import { StashPage } from '../../modules/repositories/StashPage'
import { TagsPage } from '../../modules/repositories/TagsPage'
import { BranchesPage } from '../../modules/repositories/BranchesPage'
import { useCallback, useEffect, useMemo, useRef, useState, useSyncExternalStore } from 'react'
import { ArrowDown, ArrowUp, ChevronDown, ChevronUp, ExternalLink, FolderOpen, FolderGit2, GitBranch, LoaderCircle, PanelLeftClose, PanelLeftOpen, Plus, RefreshCw, Search, Settings, Star, Terminal } from 'lucide-react'
import { navigation, type PageId } from '../../app/navigation'
import { searchWorkspace, type WorkspaceSearchResult } from '../../app/workspaceSearch'
import { useAppInfo } from '../../services/bridge/useAppInfo'
import { Dashboard } from '../../modules/dashboard/Dashboard'
import { SettingsPage } from '../../modules/settings/SettingsPage'
import { OperationsPage, RecentOperations } from '../../modules/operations/OperationsPage'
import { CatalogPage, type Catalog, type WorkspaceAction } from '../../modules/repositories/CatalogPage'

import { SyncPage, type SyncAction } from '../../modules/repositories/SyncPage'
import { HistoryPage } from '../../modules/repositories/HistoryPage'
import { RepositoryReadPage } from '../../modules/repositories/RepositoryReadPage'

const repoTabs = ['Resumen', 'Cambios', 'Historial', 'Ramas', 'Tags', 'Stash', 'Remotos']
const connectionLabels = {
  waiting: 'Esperando conexión', connected: 'Backend conectado', unavailable: 'Bridge no disponible', error: 'Error de conexión',
}

export function AppShell() {
  const [repoView, setRepoView] = useState<'Resumen' | 'Cambios' | 'Historial' | 'Remotos' | 'Ramas' | 'Tags' | 'Stash'>('Resumen')
  const [syncIntent, setSyncIntent] = useState<SyncAction | null>(null)
  const [page, setPage] = useState<PageId>('dashboard')
  const [preferences, setPreferences] = useState(defaultPreferences)
  const { theme, sidebar_compact: compact, density, operations_panel_open: operationsOpen, editor } = preferences
  const [preferencesReady, setPreferencesReady] = useState(false)
  const [preferenceError, setPreferenceError] = useState('')
  const [preferenceQueue] = useState(createPreferenceQueue)
  const [query, setQuery] = useState('')
  const [catalog, setCatalog] = useState<Catalog | null>(null)
  const [selectedId, setSelectedId] = useState<number | null>(null)
  const [catalogError, setCatalogError] = useState('')
  const [busy, setBusy] = useState(false)
  const [openingTool, setOpeningTool] = useState(false)
  const notifications = useSyncExternalStore(notificationStore.subscribe, notificationStore.getSnapshot)
  const runningRepositories = useMemo(() => new Set(notifications.filter(item => item.status === 'running' && item.repositoryId !== undefined).map(item => item.repositoryId)), [notifications])
  const sortedRepositories = useMemo(() => [...(catalog?.repositories ?? [])].sort((a, b) => b.is_favorite - a.is_favorite), [catalog])
  const selected = catalog?.repositories.find(r => r.id === selectedId)
  const searchRef = useRef<HTMLInputElement>(null)
  const searchResultsRef = useRef<HTMLDivElement>(null)
  const { info, connection, git } = useAppInfo()
  useEffect(() => {
    if (connection !== 'connected') return
    let active = true
    async function load() {
      try {
        const result = await window.pywebview?.api.get_repository_catalog?.()
        if (!active) return
        if (result?.ok && result.data) {
          setCatalog(result.data)
          const remembered = savedSelection(result.data)
          setSelectedId(remembered)
          if (remembered !== null) setPage('repositories')
        }
        else setCatalogError(result?.message ?? 'Catálogo no disponible.')
      } catch {
        if (active) setCatalogError('No se pudo consultar el catálogo.')
      }
    }
    void load()
    return () => { active = false }
  }, [connection])

  useEffect(() => {
    if (connection !== 'connected') return
    let active = true
    async function loadPreferences() {
      try {
        const result = await window.pywebview?.api.get_interface_preferences?.()
        if (!active) return
        if (!result?.ok || !result.data) throw new Error(result?.message ?? 'Preferencias no disponibles.')
        setPreferences(result.data)
      } catch {
        if (active) setPreferenceError('No se pudieron cargar las preferencias guardadas.')
      } finally {
        if (active) setPreferencesReady(true)
      }
    }
    void loadPreferences()
    return () => { active = false }
  }, [connection])

  const appearanceDisabled = connection === 'waiting' || (connection === 'connected' && !preferencesReady)

  function changePreference<K extends keyof InterfacePreferences>(key: K, value: InterfacePreferences[K]) {
    if (appearanceDisabled) return
    setPreferences(current => ({ ...current, [key]: value }))
    if (connection !== 'connected') {
      setPreferenceError('Cambios de apariencia disponibles solo durante esta sesión.')
      return
    }
    void preferenceQueue.enqueue(async () => {
      const result = await window.pywebview?.api.save_interface_preference?.(key, value)
      if (!result?.ok) throw new Error(result?.message ?? 'No se pudo guardar la preferencia.')
    }).catch(() => setPreferenceError('No se pudo guardar un ajuste. Volvé a seleccionarlo.'))
  }

  function rememberRepository(workspaceId: number, repositoryId: number) {
    void preferenceQueue.enqueue(async () => {
      const result = await window.pywebview?.api.save_last_repository?.(workspaceId, repositoryId)
      if (!result?.ok) throw new Error(result?.message ?? 'No se pudo guardar la selección.')
    }).catch(() => setPreferenceError('No se pudo guardar el último repositorio. Volvé a seleccionarlo.'))
  }

  const updateCatalog = useCallback((next: Catalog) => {
    setCatalog(current => current && current.workspace.id !== next.workspace.id ? current : next)
  }, [])

  async function openTool(tool: ExternalTool) {
    if (!selected || selected.trust_status !== 'trusted' || openingTool || runningRepositories.has(selected.id)) return
    const label = tool === 'terminal' ? 'Terminal (CMD)' : tool === 'explorer' ? 'Explorador' : editorLabels[tool]
    setOpeningTool(true)
    setCatalogError('')
    try {
      const result = await notifyResult(`Solicitar apertura: ${label}`, selected.name, () => window.pywebview?.api.open_repository_tool?.(selected.id, tool), response => response.ok === true)
      if (!result?.ok) throw new Error(result?.message ?? 'No se pudo abrir la herramienta.')
    } catch (err) {
      setCatalogError(err instanceof Error ? err.message : 'No se pudo abrir la herramienta.')
      // Refresh trust status if the worktree identity changed.
      try {
        const latest = await window.pywebview?.api.get_repository_catalog?.()
        if (latest?.ok && latest.data) updateCatalog(latest.data)
      } catch { /* Preserve the original launch error. */ }
    } finally { setOpeningTool(false) }
  }

  async function manageWorkspace(action: WorkspaceAction, wid: number, name = '', rid = 0): Promise<boolean> {
    if (busy) return false
    setBusy(true)
    setCatalogError('')
    try {
      await preferenceQueue.flush()
      const result = await notifyResult('Actualizar espacio de trabajo', name || catalog?.workspace.name || '', () => window.pywebview?.api.manage_workspace?.(action, wid, name, rid))
      if (!result?.ok || !result.data) throw new Error(result?.message ?? 'No se pudo actualizar el espacio.')
      setCatalog(result.data)
      if (result.data.workspace.id !== catalog?.workspace.id || !result.data.repositories.some(r => r.id === selectedId)) {
        setSelectedId(savedSelection(result.data))
        setRepoView('Resumen')
        setSyncIntent(null)
      }
      return true
    } catch (err) {
      setCatalogError(err instanceof Error ? err.message : 'Error al actualizar el espacio.')
      return false
    } finally { setBusy(false) }
  }

  async function changeFavorite(id: number, favorite: boolean) {
    if (busy || !catalog) return
    const workspaceId = catalog.workspace.id
    setBusy(true)
    setCatalogError('')
    try {
      const result = await notifyResult(favorite ? 'Agregar a favoritos' : 'Quitar de favoritos', catalog.repositories.find(repo => repo.id === id)?.name ?? '', () => window.pywebview?.api.set_repository_favorite?.(workspaceId, id, favorite))
      if (!result?.ok || !result.data) throw new Error(result?.message ?? 'No se pudo actualizar el favorito.')
      updateCatalog(result.data)
    } catch (err) {
      setCatalogError(err instanceof Error ? err.message : 'Error al actualizar el favorito.')
    } finally { setBusy(false) }
  }

  async function addRepository() {
    if (busy) return
    setBusy(true)
    setCatalogError('')
    try {
      const result = await notifyResult('Registrar repositorio', '', () => window.pywebview?.api.add_repository?.())
      if (result?.cancelled) return
      if (!result?.ok || !result.data) {
        setCatalogError(result?.message ?? 'No se pudo registrar el repositorio.')
        return
      }
      setCatalog(result.data)
      setSelectedId(result.repository_id ?? null)
      if (result.repository_id != null) rememberRepository(result.data.workspace.id, result.repository_id)
      setRepoView('Resumen')
      navigate('repositories')
    } catch {
      setCatalogError('Error al registrar el repositorio.')
    } finally {
      setBusy(false)
    }
  }
  function selectRepository(id: number) {
    setSelectedId(id); setRepoView('Resumen'); setSyncIntent(null); navigate('repositories')
    if (catalog) rememberRepository(catalog.workspace.id, id)
  }
  const toolsDisabled = connection !== 'connected' || info?.platform !== 'Windows' || !window.pywebview?.api.open_repository_tool || selected?.trust_status !== 'trusted' || runningRepositories.has(selected?.id ?? -1) || openingTool
  const catalogAvailable = connection === 'connected' && Boolean(window.pywebview?.api.add_repository)
  const gitLabel = git?.status === 'available' ? `Git ${git.version}`
    : git?.status === 'not_found' ? 'Git no encontrado'
    : git?.status === 'error' ? 'Git: error de detección' : 'Git: pendiente de consulta'
  const current = navigation.find(item => item.id === page) ?? navigation[0]
  const matches = useMemo(() => searchWorkspace(query, navigation, catalog?.repositories ?? []), [query, catalog])
  const trustLabel = selected ? { pending: 'Pendiente de autorización', trusted: 'Autorizado', restricted: 'Restringido' }[selected.trust_status] : ''
  const gitActionsDisabled = connection !== 'connected' || selected?.trust_status !== 'trusted' || runningRepositories.has(selected?.id ?? -1)

  function openSearchResult(result: WorkspaceSearchResult<PageId>) {
    if (result.kind === 'section') navigate(result.id)
    else selectRepository(result.id)
    document.getElementById('main-content')?.focus()
  }

  useEffect(() => {
    const media = window.matchMedia('(prefers-color-scheme: dark)')
    const apply = () => { document.documentElement.dataset.theme = theme === 'system' ? (media.matches ? 'dark' : 'light') : theme }
    apply()
    media.addEventListener('change', apply)
    return () => media.removeEventListener('change', apply)
  }, [theme])

  useEffect(() => {
    const handleKey = (event: KeyboardEvent) => {
      if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === 'k') {
        event.preventDefault()
        searchRef.current?.focus()
      }
    }
    window.addEventListener('keydown', handleKey)
    return () => window.removeEventListener('keydown', handleKey)
  }, [])

  function openSync(action: SyncAction) { setSyncIntent(action); setRepoView('Remotos'); navigate('repositories') }
  function navigate(id: PageId) { setPage(id); setQuery('') }

  return (
    <div className={`app-shell ${compact ? 'compact' : ''}`} data-density={density}>
      <a className="skip-link" href="#main-content">Ir al contenido</a>
      <header className="topbar">
        <div className="brand"><div className="brand-mark"><GitBranch size={21} aria-hidden="true" /></div><strong>Gitin<span>WorkSpace</span></strong></div>
        <div className="workspace-control"><span>Workspace</span><select className="workspace-select" aria-label="Espacio de trabajo activo" disabled={!catalog || busy || !window.pywebview?.api.manage_workspace} value={catalog?.workspace.id ?? ''} onChange={event => void manageWorkspace('switch', Number(event.target.value))}>{catalog ? catalog.workspaces.map(w => <option key={w.id} value={w.id}>{w.name}</option>) : <option value="">Sin seleccionar</option>}</select></div>
        <div className="search-wrap" onBlur={event => { if (!event.currentTarget.contains(event.relatedTarget)) setQuery('') }}>
          <form className="global-search" role="search" onSubmit={event => { event.preventDefault(); if (matches.length === 1) openSearchResult(matches[0]); else searchResultsRef.current?.querySelector('button')?.focus() }}>
            <Search size={17} aria-hidden="true" /><input ref={searchRef} aria-label="Buscar secciones y repositorios" placeholder="Buscar proyectos o secciones…" value={query} onChange={event => setQuery(event.target.value)} onKeyDown={event => {
              if (event.key === 'Escape') setQuery('')
              if (event.key === 'ArrowDown' && matches.length) { event.preventDefault(); searchResultsRef.current?.querySelector('button')?.focus() }
            }} /><kbd>Ctrl K</kbd>
          </form>
          {query.trim() && <div className="search-results" ref={searchResultsRef} onKeyDown={event => {
            if (event.key === 'Escape') { event.preventDefault(); searchRef.current?.focus(); setQuery(''); return }
            if (event.key !== 'ArrowDown' && event.key !== 'ArrowUp') return
            const buttons = Array.from(event.currentTarget.querySelectorAll('button'))
            const index = buttons.findIndex(button => button === document.activeElement)
            if (index < 0) return
            event.preventDefault()
            if (event.key === 'ArrowUp' && index === 0) searchRef.current?.focus()
            else buttons[Math.max(0, Math.min(buttons.length - 1, index + (event.key === 'ArrowDown' ? 1 : -1)))]?.focus()
          }}>
            <p className="search-caption" role="status">{matches.length ? `Resultados (${matches.length}${matches.length === 10 ? ' máx.' : ''})` : 'Sin coincidencias'}</p>
            {matches.map(item => <button type="button" key={`${item.kind}:${item.id}`} onClick={() => openSearchResult(item)}>
              {item.kind === 'repository' ? <FolderGit2 size={17} aria-hidden="true" /> : <Search size={17} aria-hidden="true" />}
              <span><strong>{item.label}</strong><small>{item.kind === 'repository' ? item.path : 'Sección'}</small></span>
            </button>)}
          </div>}
        </div>
        <NotificationCenter onOperations={() => navigate('operations')} />
        <button type="button" className="button top-settings" aria-label="Configuración" onClick={() => navigate('settings')} title="Configuración"><Settings size={18} aria-hidden="true" /></button>
      </header>
      <aside className="sidebar">
        <div className="sidebar-heading"><span>WORKSPACE</span><button type="button" className="icon-button" aria-label={compact ? 'Expandir barra lateral' : 'Compactar barra lateral'} disabled={appearanceDisabled} onClick={() => changePreference('sidebar_compact', !compact)}>{compact ? <PanelLeftOpen size={18} /> : <PanelLeftClose size={18} />}</button></div>
        <nav aria-label="Navegación principal">{navigation.map(({ id, label, icon: Icon }) => <button type="button" key={id} className={`nav-item ${page === id ? 'active' : ''}`} title={label} aria-label={label} aria-current={page === id ? 'page' : undefined} onClick={() => navigate(id)}><Icon size={20} aria-hidden="true" /><span>{label}</span></button>)}</nav>
        <div className="projects"><h3>Mis proyectos</h3>{catalog?.repositories.length ? sortedRepositories.map(repo => <button type="button" key={repo.id} className={`nav-item project-item ${page === 'repositories' && selectedId === repo.id ? 'active' : ''}`} title={repo.path} aria-label={`Abrir repositorio ${repo.name}`} aria-current={page === 'repositories' && selectedId === repo.id ? 'true' : undefined} onClick={() => selectRepository(repo.id)}><FolderGit2 size={17} /><span>{repo.name}</span>{runningRepositories.has(repo.id) && <LoaderCircle size={14} className="task-spinner" aria-label="Tarea en curso" />}{repo.is_favorite === 1 && <Star className="project-favorite" size={13} fill="currentColor" aria-label="Favorito" />}</button>) : <p>{catalog ? 'Sin repositorios registrados.' : 'Catálogo pendiente de conexión.'}</p>}</div>
        <button type="button" className="button add-repo" disabled={!catalogAvailable || busy} title="Registrar repositorio local" onClick={() => void addRepository()}><Plus size={18} /><span>Agregar repositorio</span></button>
      </aside>
      <div className="workspace-body">
        <header className="context-header">
          <div className="context-title"><span className="eyebrow">{catalog?.workspace.name ?? 'GitinWorkSpace'}</span><h1><current.icon size={24} aria-hidden="true" />{current.label}</h1>
            {page === 'repositories' && <div className="repository-context">{selected ? <><FolderGit2 size={15} aria-hidden="true" /><strong title={selected.path}>{selected.name}</strong><span className={`trust-label ${selected.trust_status}`}>{trustLabel}</span></> : <span>Seleccioná o agregá un repositorio para comenzar.</span>}</div>}
          </div>
          {page === 'repositories' && selected && <div className="toolbar" role="group" aria-label={`Acciones Git para ${selected.name}`}>
            <div className="toolbar-group" role="group" aria-label="Sincronización">
              <button className="button" title="Actualizar referencias remotas sin integrar cambios" disabled={gitActionsDisabled} onClick={() => openSync('fetch')}><RefreshCw size={16} aria-hidden="true" />Fetch</button>
              <button className="button" title="Descargar e integrar cambios mediante fast-forward" disabled={gitActionsDisabled} onClick={() => openSync('pull')}><ArrowDown size={16} aria-hidden="true" />Pull</button>
              <button className="button" title="Publicar commits locales" disabled={gitActionsDisabled} onClick={() => openSync('push')}><ArrowUp size={16} aria-hidden="true" />Push</button>
            </div>
            <div className="toolbar-group" role="group" aria-label="Herramientas externas">
              <button type="button" className="button primary" disabled={toolsDisabled || !preferencesReady} title={`Abrir con ${editorLabels[editor]}`} onClick={() => void openTool(editor)}><ExternalLink size={16} aria-hidden="true" />Abrir editor</button>
              <button type="button" className="button" disabled={toolsDisabled} title="Abrir terminal CMD en el repositorio" aria-label="Abrir terminal CMD" onClick={() => void openTool('terminal')}><Terminal size={16} aria-hidden="true" /></button>
              <button type="button" className="button" disabled={toolsDisabled} title="Abrir carpeta en el Explorador" aria-label="Abrir carpeta en el Explorador" onClick={() => void openTool('explorer')}><FolderOpen size={16} aria-hidden="true" /></button>
            </div>
          </div>}
        </header>
        {page === 'repositories' && <div className="repo-tabs" aria-label="Vistas del repositorio">{repoTabs.map(tab => <button type="button" key={tab} className={repoView === tab ? 'active' : ''} aria-pressed={repoView === tab} disabled={tab !== 'Resumen' && (!selected || !['Cambios', 'Historial', 'Remotos', 'Ramas', 'Tags', 'Stash'].includes(tab))} onClick={() => { if (tab === 'Resumen' || tab === 'Cambios' || tab === 'Historial' || tab === 'Remotos' || tab === 'Ramas' || tab === 'Tags' || tab === 'Stash') { setSyncIntent(null); setRepoView(tab) } }}>{tab === 'Cambios' ? 'Commit' : tab}</button>)}</div>}
        <main className={`content ${page === 'repositories' && selected && repoView === 'Cambios' ? 'changes-content' : ''}`} id="main-content" tabIndex={-1}>
          {preferenceError && <div className="catalog-error preference-warning" role="alert">{preferenceError}<button type="button" className="button" onClick={() => setPreferenceError('')}>Cerrar</button></div>}
          {catalogError && <p className="catalog-error" role="alert">{catalogError}</p>}
          <RepositoryTaskGate key={`${page}:${selectedId ?? 0}:${page === 'repositories' ? repoView : ''}`} repositoryId={page === 'repositories' || page === 'settings' ? selectedId : null}>
          {page === 'workspaces' && <WorkspacePage key={catalog?.workspace.id ?? 0} catalog={catalog} busy={busy} onAction={manageWorkspace} />}
          {page === 'dashboard' && <Dashboard catalog={catalog} connected={connection === 'connected'} onSelect={selectRepository} onRepositories={() => navigate('repositories')} />}
          {page === 'settings' && <SettingsPage editor={editor} onEditor={value => changePreference('editor', value)} theme={theme} onTheme={value => changePreference('theme', value)} compact={compact} onCompact={value => changePreference('sidebar_compact', value)} density={density} onDensity={value => changePreference('density', value)} operationsOpen={operationsOpen} onOperationsOpen={value => changePreference('operations_panel_open', value)} disabled={appearanceDisabled} git={git} repository={selected} />}
          {(page === 'favorites' || (page === 'repositories' && (repoView === 'Resumen' || !selected))) && <CatalogPage repositories={catalog?.repositories ?? []} selectedId={selectedId} onSelect={selectRepository} onFavorite={(id, favorite) => void changeFavorite(id, favorite)} onRepositories={() => navigate('repositories')} favoriteAvailable={connection === 'connected' && Boolean(window.pywebview?.api.set_repository_favorite)} favorites={page === 'favorites'} onAdd={() => void addRepository()} busy={busy} available={catalogAvailable} onCatalog={updateCatalog} />}
          {page === 'repositories' && selected && repoView === 'Cambios' && <RepositoryReadPage key={`${selected.id}:${selected.trust_status}:${repoView}`} repository={selected} view={repoView} onCatalog={updateCatalog} />}
          {page === 'repositories' && selected && repoView === 'Historial' && <HistoryPage key={`${selected.id}:${selected.trust_status}`} repository={selected} onCatalog={updateCatalog} />}
          {page === 'repositories' && selected && repoView === 'Ramas' && <BranchesPage key={`${selected.id}:${selected.trust_status}`} repository={selected} onPublish={() => openSync('push')} />}
          {page === 'repositories' && selected && repoView === 'Stash' && <StashPage key={`${selected.id}:${selected.trust_status}`} repository={selected} />}
          {page === 'repositories' && selected && repoView === 'Tags' && <TagsPage key={`${selected.id}:${selected.trust_status}`} repository={selected} />}
          {page === 'repositories' && selected && repoView === 'Remotos' && <SyncPage key={`${selected.id}:${selected.trust_status}`} repository={selected} intent={syncIntent} />}
          {page === 'operations' && <OperationsPage connected={connection === 'connected'} />}
          </RepositoryTaskGate>
        </main>
        <section className="operations-panel"><button type="button" className="operations-toggle" aria-expanded={operationsOpen} aria-controls="operations-content" disabled={appearanceDisabled} onClick={() => changePreference('operations_panel_open', !operationsOpen)}><Terminal size={18} />Registro de operaciones<span className="operations-hint">{operationsOpen ? 'Contraer' : 'Expandir'}</span>{operationsOpen ? <ChevronDown size={18} /> : <ChevronUp size={18} />}</button>{operationsOpen && <div id="operations-content" className="operations-content"><RecentOperations connected={connection === 'connected'} onOpen={() => navigate('operations')} /></div>}</section>
      </div>
      <footer className="statusbar"><span role="status"><i className={`status-dot ${connection === 'connected' ? 'online' : ''}`} />{connectionLabels[connection]}</span><span><GitBranch size={14} /> {gitLabel}</span><span>Repositorio: {selected?.name ?? 'sin seleccionar'}</span>{runningRepositories.size > 0 && <span role="status"><LoaderCircle size={14} className="task-spinner" /> {runningRepositories.size} de 3 tareas Git en curso</span>}<span className="status-version">{info?.platform ? `${info.platform} · ` : ''}GitinWorkSpace {info?.version ?? '—'}</span></footer>
    </div>
  )
}
