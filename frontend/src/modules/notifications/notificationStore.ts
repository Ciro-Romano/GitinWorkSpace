export type NotificationStatus = 'running' | 'succeeded' | 'failed' | 'cancelled'
export interface Notification {
  id: number
  title: string
  subject: string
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
    start(title: string, subject = '') {
      const id = ++sequence
      publish([{ id, title, subject: subject.slice(0, 160), status: 'running', startedAt: now(), finishedAt: null, read: true, toast: true }, ...entries])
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
export async function notifyResult<T extends Result>(title: string, subject: string, task: () => Promise<T> | undefined, confirm: (result: T) => boolean = result => result.ok === true && result.data != null): Promise<T | undefined> {
  const id = notificationStore.start(title, subject)
  try {
    const result = await task()
    notificationStore.finish(id, result?.cancelled ? 'cancelled' : result && confirm(result) ? 'succeeded' : 'failed')
    return result
  } catch (error) {
    notificationStore.finish(id, 'failed')
    throw error
  }
}

export async function notifyTask<T>(title: string, subject: string, task: () => Promise<T>): Promise<T> {
  const id = notificationStore.start(title, subject)
  try {
    const result = await task()
    notificationStore.finish(id, 'succeeded')
    return result
  } catch (error) {
    notificationStore.finish(id, 'failed')
    throw error
  }
}
