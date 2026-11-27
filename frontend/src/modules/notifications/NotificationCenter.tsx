import { useEffect, useState, useSyncExternalStore } from 'react'
import { Bell, CheckCircle, AlertCircle, LoaderCircle, X, MinusCircle } from 'lucide-react'
import { notificationStore, type Notification } from './notificationStore'
import './notifications.css'

const labels = { running: 'En curso', succeeded: 'Completada', failed: 'Resultado no confirmado', cancelled: 'Cancelada' }
const icons = { running: LoaderCircle, succeeded: CheckCircle, failed: AlertCircle, cancelled: MinusCircle }

function Notice({ item, toast = false }: { item: Notification; toast?: boolean }) {
  const Icon = icons[item.status]
  return <div className={`notification-item notification-${item.status}`}>
    <Icon className="notification-icon" size={19} aria-hidden="true" />
    <div className="notification-text"><strong>{item.title}</strong>{item.subject && <span>{item.subject}</span>}<span>{labels[item.status]}{item.status === 'failed' ? ' · Revisá el resultado en la sección correspondiente.' : ''}</span>{!toast && <small>{new Date(item.finishedAt ?? item.startedAt).toLocaleTimeString('es-AR', { hour: '2-digit', minute: '2-digit', second: '2-digit' })}</small>}</div>
    {toast && <button type="button" className="icon-button" aria-label={`Ocultar aviso: ${item.title}`} onClick={() => notificationStore.dismissToast(item.id)}><X size={15} /></button>}
  </div>
}

export function NotificationCenter({ onOperations }: { onOperations: () => void }) {
  const entries = useSyncExternalStore(notificationStore.subscribe, notificationStore.getSnapshot)
  const [open, setOpen] = useState(false)
  const unread = entries.filter(item => !item.read).length
  const running = entries.filter(item => item.status === 'running').length
  const toasts = entries.filter(item => item.toast).slice(0, 3)
  useEffect(() => {
    const timers = entries.filter(item => item.toast && item.finishedAt !== null).map(item => {
      const lifetime = item.status === 'failed' ? 10000 : 5000
      return window.setTimeout(() => notificationStore.dismissToast(item.id), Math.max(0, (item.finishedAt ?? 0) + lifetime - Date.now()))
    })
    return () => timers.forEach(timer => window.clearTimeout(timer))
  }, [entries])
  useEffect(() => {
    if (!open) return
    function close(event: KeyboardEvent) { if (event.key === 'Escape') setOpen(false) }
    window.addEventListener('keydown', close)
    return () => window.removeEventListener('keydown', close)
  }, [open])
  return <div className="notification-control">
    <button type="button" className="button notification-trigger" aria-label={`Notificaciones: ${unread} sin leer, ${running} en curso`} aria-expanded={open} aria-controls="notification-center" onClick={() => { if (!open) notificationStore.markRead(); setOpen(!open) }} title="Notificaciones"><Bell size={18} />{unread > 0 ? <span className="notification-count">{unread > 99 ? '99+' : unread}</span> : running > 0 ? <span className="notification-running-dot" /> : null}</button>
    {open && <section id="notification-center" className="notification-center" aria-label="Centro de notificaciones">
      <header><div><h3>Notificaciones</h3><p>{running} en curso · {unread} sin leer</p></div><button type="button" className="icon-button" aria-label="Cerrar notificaciones" onClick={() => setOpen(false)}><X size={18} /></button></header>
      <div className="notification-actions"><button className="button" disabled={!unread} onClick={() => notificationStore.markRead()}>Marcar leídas</button><button className="button" disabled={!entries.some(item => item.status !== 'running')} onClick={() => notificationStore.clearCompleted()}>Limpiar finalizadas</button></div>
      <div className="notification-list">{entries.length ? entries.map(item => <Notice key={item.id} item={item} />) : <p className="notification-empty">No hay notificaciones en esta sesión.</p>}</div>
      <footer><button className="button" onClick={() => { setOpen(false); onOperations() }}>Ver historial de operaciones</button></footer>
    </section>}
    <div className="notification-toasts" role="status" aria-live="polite" aria-relevant="additions text">{!open && toasts.map(item => <Notice key={item.id} item={item} toast />)}</div>
  </div>
}
