import { useState, useSyncExternalStore, type ReactNode } from 'react'
import { LoaderCircle } from 'lucide-react'
import { notificationStore } from './notificationStore'

/** A view opened mid-operation waits before mounting its repository controls.
 * Keep the initiating view mounted, so stage/unstage preserves its draft. */
export function RepositoryTaskGate({ repositoryId, children }: { repositoryId: number | null; children: ReactNode }) {
  const entries = useSyncExternalStore(notificationStore.subscribe, notificationStore.getSnapshot)
  const [initialTask] = useState(() => repositoryId === null ? undefined : notificationStore.getSnapshot().find(item => item.repositoryId === repositoryId && item.status === 'running')?.id)
  const waiting = entries.find(item => item.id === initialTask && item.status === 'running')
  if (waiting) return <section className="panel standalone" role="status" aria-live="polite"><h3><LoaderCircle size={18} className="task-spinner" /> {waiting.title} en curso</h3><p>{waiting.subject} está ocupado. Podés trabajar en otro repositorio mientras termina. Esta vista se habilitará automáticamente.</p></section>
  return children
}
