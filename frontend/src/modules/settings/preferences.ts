import type { Theme } from '../../app/navigation'

export type Editor = 'vscode' | 'vscode_insiders' | 'vscodium'
export type ExternalTool = Editor | 'terminal' | 'explorer'
export const editorLabels: Record<Editor, string> = { vscode: 'VS Code', vscode_insiders: 'VS Code Insiders', vscodium: 'VSCodium' }

export interface InterfacePreferences {
  theme: Theme
  sidebar_compact: boolean
  density: 'normal' | 'compact'
  operations_panel_open: boolean
  editor: Editor
}

export interface PreferenceResponse {
  ok: boolean
  message?: string
  data?: InterfacePreferences
}

export const defaultPreferences: InterfacePreferences = {
  theme: 'system', sidebar_compact: false, density: 'normal', operations_panel_open: false, editor: 'vscode',
}

export function savedSelection(catalog: { last_repository_id?: number | null; repositories: { id: number }[] }): number | null {
  const id = catalog.last_repository_id
  return typeof id === 'number' && catalog.repositories.some(repo => repo.id === id) ? id : null
}

// Serialize explicit user changes, including rapid repeated toggles.
export function createPreferenceQueue() {
  let tail: Promise<void> = Promise.resolve()
  return {
    enqueue(write: () => Promise<void>): Promise<void> {
      const result = tail.then(write)
      tail = result.catch(() => undefined)
      return result
    },
    flush: () => tail,
  }
}
