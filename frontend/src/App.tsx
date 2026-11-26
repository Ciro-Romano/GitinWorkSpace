
import { useEffect, useState } from 'react'
import { GitBranch, Monitor, Code2, Layers } from 'lucide-react'

interface AppInfo {
  name: string
  version: string
  platform: string
  python_version: string
}

declare global {
  interface Window {
    pywebview?: {
      api: {
        get_app_info: () => Promise<AppInfo>
      }
    }
  }
}

export default function App() {
  const [info, setInfo] = useState<AppInfo | null>(null)
  const [error, setError] = useState(false)

  useEffect(() => {
    async function connect() {
      if (!window.pywebview) return

      try {
        const result = await window.pywebview.api.get_app_info()
        setInfo(result)
      } catch {
        setError(true)
      }
    }

    window.addEventListener('pywebviewready', connect)
    void connect()

    return () => {
      window.removeEventListener('pywebviewready', connect)
    }
  }, [])

  return (
    <main className="welcome">
      <div className="brand-icon">
        <GitBranch size={36} />
      </div>

      <span className="eyebrow">DEVELOPER WORKSPACE</span>

      <h1>Gitin WorkSpace</h1>

      <p>Tu entorno centralizado de control de versiones.</p>

      <section className="system-grid">
        <article>
          <Layers size={22} />
          <span>Versión</span>
          <strong>{info?.version ?? '—'}</strong>
        </article>

        <article>
          <Monitor size={22} />
          <span>Plataforma</span>
          <strong>{info?.platform ?? '—'}</strong>
        </article>

        <article>
          <Code2 size={22} />
          <span>Python</span>
          <strong>{info?.python_version ?? '—'}</strong>
        </article>
      </section>

      <div className="connection-status">
        <span className={`status-dot ${info ? 'online' : ''}`} />
        {error
          ? 'Error de comunicación'
          : info
            ? 'Backend conectado'
            : 'Esperando conexión con Python'}
      </div>
    </main>
  )
}
