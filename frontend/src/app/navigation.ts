import { FolderGit2, LayoutDashboard, Settings, Star, Terminal } from 'lucide-react'

export const navigation = [
  { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { id: 'repositories', label: 'Repositorios', icon: FolderGit2 },
  { id: 'favorites', label: 'Favoritos', icon: Star },
  { id: 'operations', label: 'Operaciones', icon: Terminal },
  { id: 'settings', label: 'Configuración', icon: Settings },
] as const

export type PageId = (typeof navigation)[number]['id']
export type Theme = 'dark' | 'light' | 'system'
