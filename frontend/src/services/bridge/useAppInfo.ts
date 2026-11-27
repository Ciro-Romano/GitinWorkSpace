import type { ExternalTool, InterfacePreferences, PreferenceResponse } from '../../modules/settings/preferences'
import type { OperationResponse } from '../../modules/operations/OperationsPage'
import type { DashboardOperation, DashboardResponse, DashboardSummary } from '../../modules/dashboard/Dashboard'
import type { StashAction, StashPreview, StashState } from '../../modules/repositories/StashPage'
import type { TagAction, TagPreview, TagState } from '../../modules/repositories/TagsPage'
import type { BranchAction, BranchPreview, BranchState } from '../../modules/repositories/BranchesPage'
import type { GitIdentity } from '../../modules/repositories/IdentityEditor'
import type { SyncAction, SyncPreview, SyncResponse, SyncState } from '../../modules/repositories/SyncPage'
import { useEffect, useState } from 'react'
import type { CatalogResponse, StatusResponse, WorkspaceAction } from '../../modules/repositories/CatalogPage'

import type { CommitPreview, DiffData, ReadResponse } from '../../modules/repositories/RepositoryReadPage'

import type { HistoryData, HistoryScope, HistoryLimit } from '../../modules/repositories/HistoryPage'

interface AppInfo {
  name: string
  version: string
  platform: string
  python_version: string
}

export interface GitInfo {
  status: 'available' | 'not_found' | 'error'
  version: string | null
  path: string | null
}

declare global {
  interface Window {
    pywebview?: {
      api: {
        get_repository_stashes?: (id: number) => Promise<ReadResponse<StashState>>
        preview_stash_operation?: (id: number, action: StashAction, selector: string, message: string) => Promise<ReadResponse<StashPreview>>
        execute_stash_operation?: (id: number, action: StashAction, selector: string, message: string, token: string) => Promise<ReadResponse<StashState>>
        get_repository_tags?: (id: number) => Promise<ReadResponse<TagState>>
        preview_tag_operation?: (id: number, action: TagAction, name: string, remote: string, commit: string) => Promise<ReadResponse<TagPreview>>
        execute_tag_operation?: (id: number, action: TagAction, name: string, remote: string, commit: string, token: string) => Promise<ReadResponse<TagState>>
        get_repository_branches?: (id: number) => Promise<ReadResponse<BranchState>>
        preview_branch_operation?: (id: number, action: BranchAction, name: string, newName: string) => Promise<ReadResponse<BranchPreview>>
        execute_branch_operation?: (id: number, action: BranchAction, name: string, newName: string, token: string) => Promise<ReadResponse<BranchState>>
        get_sync_state?: (id: number, remote: string | null) => Promise<SyncResponse<SyncState>>
        preview_sync?: (id: number, remote: string, action: SyncAction) => Promise<SyncResponse<SyncPreview>>
        synchronize_repository?: (id: number, remote: string, action: SyncAction, token: string) => Promise<SyncResponse<SyncState>>
        add_origin?: (id: number, url: string) => Promise<SyncResponse<SyncState>>
        get_repository_identity?: (id: number) => Promise<ReadResponse<GitIdentity>>
        save_repository_identity?: (id: number, name: string, email: string) => Promise<ReadResponse<GitIdentity>>
        open_repository_tool?: (id: number, tool: ExternalTool) => Promise<{ ok: boolean; message?: string }>
        get_interface_preferences?: () => Promise<PreferenceResponse>
        save_interface_preference?: (key: keyof InterfacePreferences, value: InterfacePreferences[keyof InterfacePreferences]) => Promise<PreferenceResponse>
        save_last_repository?: (workspaceId: number, repositoryId: number) => Promise<PreferenceResponse>
        get_app_info: () => Promise<AppInfo>
        get_git_info?: () => Promise<GitInfo>
        get_dashboard_summary?: (id: number) => Promise<DashboardResponse<DashboardSummary>>
        get_operations?: (status: string, query: string, before: number, limit: number) => Promise<OperationResponse>
        get_dashboard_activity?: () => Promise<DashboardResponse<DashboardOperation[]>>
        manage_workspace?: (action: WorkspaceAction, workspaceId: number, name: string, repositoryId: number) => Promise<CatalogResponse>
        set_repository_favorite?: (workspaceId: number, repositoryId: number, favorite: boolean) => Promise<CatalogResponse>
        get_repository_catalog?: () => Promise<CatalogResponse>
        add_repository?: () => Promise<CatalogResponse>
        choose_clone_parent?: () => Promise<{ ok: boolean; path?: string; cancelled?: boolean; message?: string }>
        clone_repository?: (url: string, parent: string, name: string) => Promise<CatalogResponse>
        create_repository?: (parent: string, name: string, readme: boolean, template: string, author: string, email: string, origin: string) => Promise<CatalogResponse>
        set_repository_trust?: (id: number, decision: string) => Promise<CatalogResponse>
        get_repository_diff?: (id: number, path: string, area: DiffData['area']) => Promise<ReadResponse<DiffData>>
        get_repository_history?: (id: number, scope?: HistoryScope, limit?: HistoryLimit) => Promise<ReadResponse<HistoryData>>
        get_commit_preview?: (id: number) => Promise<ReadResponse<CommitPreview>>
        change_repository_index?: (id: number, path: string, action: 'stage' | 'unstage') => Promise<StatusResponse>
        commit_repository?: (id: number, message: string, token: string) => Promise<StatusResponse>
        get_repository_status?: (id: number) => Promise<StatusResponse>
      }
    }
  }
}

type Connection = 'waiting' | 'connected' | 'unavailable' | 'error'

export function useAppInfo() {
  const [info, setInfo] = useState<AppInfo | null>(null)
  const [git, setGit] = useState<GitInfo | null>(null)
  const [connection, setConnection] = useState<Connection>('waiting')

  useEffect(() => {
    let active = true
    let pending = false
    async function connect() {
      const api = window.pywebview?.api
      if (!api || pending) return
      pending = true
      try {
        const result = await api.get_app_info()
        if (!active) return
        if (!result || typeof result.version !== 'string' || typeof result.platform !== 'string') {
          throw new Error('Invalid app information')
        }
        setInfo(result)
        setConnection('connected')
        try {
          const result = await api.get_git_info?.()
          if (!active) return
          if (!result || !['available', 'not_found', 'error'].includes(result.status)) {
            throw new Error('Invalid Git information')
          }
          setGit(result)
        } catch {
          if (active) setGit({ status: 'error', version: null, path: null })
        }
      } catch {
        if (active) setConnection('error')
      } finally {
        pending = false
      }
    }
    const timer = window.setTimeout(() => {
      if (active && !window.pywebview?.api) setConnection('unavailable')
    }, 5000)
    window.addEventListener('pywebviewready', connect)
    void connect()
    return () => {
      active = false
      window.clearTimeout(timer)
      window.removeEventListener('pywebviewready', connect)
    }
  }, [])
  return { info, connection, git }
}
