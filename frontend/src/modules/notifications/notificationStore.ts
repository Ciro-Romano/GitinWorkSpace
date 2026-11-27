export type NotificationStatus = 'running' | 'succeeded' | 'failed' | 'cancelled'
export interface Notification {
  id: number
  title: string
  subject: string
  repositoryId?: number
  status: NotificationStatus
  startedAt: number
  finishedAt: number | null
  read: boolean
  toast: boolean
}

export function createNotificationStore(now: () => number = Date.now) {
  let sequence = 0
  let entries: Notification[] = []
  const listeners = new Set<() => void>()
  function publish(next: Notification[]) {
    let completed = 0
    entries = next.filter(item => item.status === 'running' || ++completed <= 100)
    listeners.forEach(listener => listener())
  }
  return {
    getSnapshot: () => entries,
    subscribe(listener: () => void) {
      listeners.add(listener)
      return () => { listeners.delete(listener) }
    },
    start(title: string, subject = '', repositoryId?: number) {
      if (repositoryId !== undefined) {
        const active = entries.filter(item => item.status === 'running' && item.repositoryId !== undefined)
        if (active.some(item => item.repositoryId === repositoryId)) throw new Error('Ya hay una tarea en curso en este repositorio.')
        if (active.length >= 3) throw new Error('Hay tres tareas Git en curso. Intentá nuevamente cuando termine alguna.')
      }
      const id = ++sequence
      publish([{ id, title, subject: subject.slice(0, 160), repositoryId, status: 'running', startedAt: now(), finishedAt: null, read: true, toast: true }, ...entries])
      return id
    },
    finish(id: number, status: Exclude<NotificationStatus, 'running'>) {
      if (!entries.some(item => item.id === id && item.status === 'running')) return
      publish(entries.map(item => item.id === id ? { ...item, status, finishedAt: now(), read: status === 'cancelled', toast: status !== 'cancelled' } : item))
    },
    dismissToast(id: number) { publish(entries.map(item => item.id === id ? { ...item, toast: false } : item)) },
    markRead() { publish(entries.map(item => ({ ...item, read: true }))) },
    clearCompleted() { publish(entries.filter(item => item.status === 'running')) },
  }
}

export const notificationStore = createNotificationStore()

type Result = { ok: boolean; data?: unknown; cancelled?: boolean }
export async function notifyResult<T extends Result>(title: string, subject: string, task: () => Promise<T> | undefined, confirm: (result: T) => boolean = result => result.ok === true && result.data != null, repositoryId?: number): Promise<T | undefined> {
  const id = notificationStore.start(title, subject, repositoryId)
  try {
    const result = await task()
    notificationStore.finish(id, result?.cancelled ? 'cancelled' : result && confirm(result) ? 'succeeded' : 'failed')
    return result
  } catch (error) {
    notificationStore.finish(id, 'failed')
    throw error
  }
}

export async function notifyTask<T>(title: string, subject: string, task: () => Promise<T>, repositoryId?: number): Promise<T> {
  const id = notificationStore.start(title, subject, repositoryId)
  try {
    const result = await task()
    notificationStore.finish(id, 'succeeded')
    return result
  } catch (error) {
    notificationStore.finish(id, 'failed')
    throw error
  }
}

export function notifyRepositoryResult<T extends Result>(repositoryId: number, title: string, subject: string, task: () => Promise<T> | undefined): Promise<T | undefined> {
  return notifyResult(title, subject, task, undefined, repositoryId)
}

export function notifyRepositoryTask<T>(repositoryId: number, title: string, subject: string, task: () => Promise<T>): Promise<T> {
  return notifyTask(title, subject, task, repositoryId)
}
