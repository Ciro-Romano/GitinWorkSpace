import { notifyRepositoryResult } from '../notifications/notificationStore'
import { useState } from 'react'
import { ClonePanel } from './ClonePanel'
import { CreatePanel } from './CreatePanel'
import { describeFileStatus } from './fileStatus'
import { FolderGit2, Star } from 'lucide-react'
import { EmptyState } from '../../components/ui/EmptyState'

export interface Repository {
  id: number
  name: string
  path: string
  trust_status: 'pending' | 'trusted' | 'restricted'
  is_favorite: number
}

export interface Workspace { id: number; name: string; repository_count: number }
export type WorkspaceAction = 'create' | 'switch' | 'rename' | 'delete' | 'attach' | 'detach'

export interface Catalog {
  workspace: { id: number; name: string }
  repositories: Repository[]
  last_repository_id?: number | null
  workspaces: Workspace[]
  available_repositories: Pick<Repository, 'id' | 'name' | 'path'>[]
}

export interface CatalogResponse {
  ok: boolean
  data?: Catalog
  message?: string
  repository_id?: number
  cancelled?: boolean
}

export interface RepositoryStatus {
  branch: string
  clean: boolean
  files: { code: string; path: string; original_path: string | null }[]
}

export interface StatusResponse {
  ok: boolean
  data?: RepositoryStatus
  message?: string
}

const trustLabels = { pending: 'Confianza pendiente', trusted: 'Autorizado', restricted: 'Restringido' }

export function CatalogPage({ repositories, selectedId, onSelect, favorites, onAdd, busy, available, onCatalog, onFavorite, onRepositories, favoriteAvailable }: {
  repositories: Repository[]
  selectedId: number | null
  onSelect: (id: number) => void
  favorites: boolean
  onFavorite: (id: number, favorite: boolean) => void
  onRepositories: () => void
  favoriteAvailable: boolean
  onAdd: () => void
  busy: boolean
  available: boolean
  onCatalog: (catalog: Catalog) => void
}) {
  const rows = favorites ? repositories.filter(r => r.is_favorite === 1) : repositories
  const selected = rows.find(r => r.id === selectedId)
  return (
    <section className="panel standalone catalog-panel">
      <h3><FolderGit2 size={18} /> {favorites ? 'Repositorios favoritos' : 'Repositorios registrados'} <span className="muted-tag">{rows.length}</span></h3>
      {!rows.length ? <EmptyState icon={FolderGit2} title={favorites ? 'Sin favoritos' : 'Sin repositorios registrados'} description={favorites ? 'Marcá la estrella junto a un repositorio para tenerlo siempre a mano.' : 'Agregá la carpeta raíz de un repositorio Git existente.'} /> : (
        <div className="catalog-list">{rows.map(repo => <div className="catalog-favorite-row" key={repo.id}><button type="button" className={`catalog-row ${repo.id === selectedId ? 'selected' : ''}`} onClick={() => onSelect(repo.id)}><FolderGit2 size={21} /><span><strong>{repo.name}</strong><small>{repo.path}</small></span><span className="muted-tag">{trustLabels[repo.trust_status]}</span></button><button type="button" className={`icon-button favorite-toggle ${repo.is_favorite === 1 ? 'marked' : ''}`} aria-label={`${repo.is_favorite === 1 ? 'Quitar de favoritos' : 'Agregar a favoritos'}: ${repo.name}`} title={repo.is_favorite === 1 ? 'Quitar de favoritos' : 'Agregar a favoritos'} aria-pressed={repo.is_favorite === 1} disabled={busy || !favoriteAvailable} onClick={() => onFavorite(repo.id, repo.is_favorite !== 1)}><Star size={19} fill={repo.is_favorite === 1 ? 'currentColor' : 'none'} /></button></div>)}</div>
      )}
      {favorites && !rows.length && <div className="catalog-actions"><button type="button" className="button" onClick={onRepositories}>Ver repositorios</button></div>}
      {!favorites && <div className="catalog-actions"><button type="button" className="button primary" disabled={!available || busy} onClick={onAdd}>Agregar repositorio</button></div>}
      {!favorites && <CreatePanel available={available && !busy} onDone={(catalog, id) => { onCatalog(catalog); onSelect(id) }} />}
      {!favorites && <ClonePanel available={available && !busy} onDone={(catalog, id) => { onCatalog(catalog); onSelect(id) }} />}
      {!favorites && selected && <RepositoryDetails key={selected.id} repository={selected} onCatalog={onCatalog} />}
    </section>
  )
}


function RepositoryDetails({ repository, onCatalog }: {
  repository: Repository
  onCatalog: (catalog: Catalog) => void
}) {
  const [status, setStatus] = useState<RepositoryStatus | null>(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [confirming, setConfirming] = useState(false)
  const api = window.pywebview?.api

  async function trust(decision: 'trusted' | 'restricted') {
    setBusy(true)
    setError('')
    setStatus(null)
    setConfirming(false)
    try {
      const response = await notifyRepositoryResult(repository.id, 'Actualizar autorización', repository.name, () => api?.set_repository_trust?.(repository.id, decision))
      if (!response?.ok || !response.data) throw new Error(response?.message ?? 'No se pudo actualizar la confianza.')
      onCatalog(response.data)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Error de confianza.')
    } finally {
      setBusy(false)
    }
  }

  async function refresh() {
    setBusy(true)
    setError('')
    setStatus(null)
    try {
      const response = await api?.get_repository_status?.(repository.id)
      if (!response?.ok || !response.data) {
        const catalog = await api?.get_repository_catalog?.()
        if (catalog?.ok && catalog.data) onCatalog(catalog.data)
        throw new Error(response?.message ?? 'No se pudo consultar el estado.')
      }
      setStatus(response.data)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Error de consulta.')
    } finally {
      setBusy(false)
    }
  }

  return <div className="catalog-details">
    <strong>{repository.name}</strong><p>{repository.path}</p>
    <p>{trustLabels[repository.trust_status]}</p>
    <div className="inspection-actions">
      {repository.trust_status === 'trusted' ? <>
        <button className="button primary" disabled={busy || !api?.get_repository_status} onClick={() => void refresh()}>Consultar estado</button>
        <button className="button" disabled={busy} onClick={() => void trust('restricted')}>Revocar confianza</button>
      </> : <button className="button primary" disabled={busy || !api?.set_repository_trust} onClick={() => setConfirming(true)}>Autorizar repositorio</button>}
    </div>
    {confirming && <div className="inspection-confirm" role="group" aria-label="Confirmar confianza">
      <p>Autorizá únicamente repositorios que conozcas. Git puede ejecutar programas configurados en un repositorio. Esta versión restringe las consultas, pero no ofrece aislamiento completo.</p>
      <div className="inspection-actions"><button className="button primary" disabled={busy} onClick={() => void trust('trusted')}>Confirmar autorización</button><button className="button" onClick={() => setConfirming(false)}>Cancelar</button></div>
    </div>}
    {busy && <p role="status">Procesando…</p>}
    {error && <p role="alert" className="catalog-error">{error}</p>}
    {status && repository.trust_status === 'trusted' && <div className="inspection-result">
      <h3>Rama: {status.branch}</h3>
      <p>{status.clean ? 'Sin cambios detectados' : `${status.files.length} archivos con cambios`} · Consulta local (sin submódulos)</p>
      <p>Estado de cada archivo y su preparación para el próximo commit.</p>
      {status.files.length > 0 && <div className="inspection-files" role="region" aria-label="Archivos con cambios" tabIndex={0}>
        {status.files.map((file, index) => <div className="inspection-file" key={`${index}:${file.path}`}><span className="catalog-file-status">{describeFileStatus(file.code)}</span><span>{file.path}{file.original_path ? ` ← ${file.original_path}` : ''}</span></div>)}
      </div>}
    </div>}
  </div>
}
