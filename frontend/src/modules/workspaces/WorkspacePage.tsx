import { useState } from 'react'
import { Layers, Plus, FolderGit2 } from 'lucide-react'
import type { Catalog, WorkspaceAction } from '../repositories/CatalogPage'
import './workspaces.css'

type Action = (action: WorkspaceAction, wid: number, name?: string, rid?: number) => Promise<boolean>

export function WorkspacePage({ catalog, busy, onAction }: { catalog: Catalog | null; busy: boolean; onAction: Action }) {
  const [name, setName] = useState('')
  const [rename, setRename] = useState('')
  const [attachment, setAttachment] = useState('')
  const [confirmation, setConfirmation] = useState<{ action: 'delete' | 'detach'; wid: number; rid?: number; label: string } | null>(null)
  const wid = catalog?.workspace.id ?? 0
  const general = catalog?.workspace.name.toLowerCase() === 'general'
  const disabled = busy || !catalog
  const confirmed = confirmation?.wid === wid ? confirmation : null
  async function submitName(action: 'create' | 'rename', value: string) {
    if (await onAction(action, wid, value)) { setName(''); setRename(''); setConfirmation(null) }
  }
  return <div className="workspace-page">
    <div className="section-intro"><div><h2>Organizá tus proyectos</h2><p>Un repositorio puede pertenecer a varios espacios, sin duplicar archivos.</p></div></div>
    <section className="panel workspace-panel"><h3><Layers size={19} /> Espacios de trabajo</h3>
      <div className="workspace-list">{catalog?.workspaces.map(w => <button key={w.id} type="button" className={`workspace-row ${w.id === wid ? 'selected' : ''}`} disabled={disabled} onClick={() => { setRename(''); setAttachment(''); setConfirmation(null); void onAction('switch', w.id) }}><span><strong>{w.name}</strong><small>{w.repository_count} repositorios</small></span>{w.id === wid && <span className="muted-tag">Activo</span>}</button>)}</div>
      <form className="workspace-form" onSubmit={e => { e.preventDefault(); void submitName('create', name) }}><label>Nuevo espacio<input value={name} maxLength={60} onChange={e => setName(e.target.value)} placeholder="Ej. Proyectos personales" disabled={disabled} /></label><button className="button primary" disabled={disabled || !name.trim()}><Plus size={16} /> Crear</button></form>
      {!general && catalog && <><form className="workspace-form" onSubmit={e => { e.preventDefault(); void submitName('rename', rename) }}><label>Renombrar {catalog.workspace.name}<input value={rename} maxLength={60} onChange={e => setRename(e.target.value)} placeholder={catalog.workspace.name} disabled={disabled} /></label><button className="button" disabled={disabled || !rename.trim()}>Renombrar</button></form><button className="button" disabled={disabled || catalog.repositories.length > 0} onClick={() => setConfirmation({ action: 'delete', wid, label: catalog.workspace.name })}>Eliminar espacio vacío</button></>}
    </section>
    <section className="panel workspace-panel"><h3><FolderGit2 size={19} /> Repositorios de {catalog?.workspace.name ?? '—'}</h3>
      {!catalog?.repositories.length && <p>Este espacio todavía no tiene repositorios.</p>}
      {catalog?.repositories.map(r => <div className="workspace-row" key={r.id}><span><strong>{r.name}</strong><small>{r.path}</small></span><button type="button" className="button" disabled={disabled} onClick={() => setConfirmation({ action: 'detach', wid, rid: r.id, label: r.name })}>Quitar</button></div>)}
      <form className="workspace-form" onSubmit={async e => { e.preventDefault(); if (await onAction('attach', wid, '', Number(attachment))) setAttachment('') }}><label>Vincular repositorio registrado<select value={attachment} onChange={e => setAttachment(e.target.value)} disabled={disabled || !catalog?.available_repositories.length}><option value="">Seleccioná un repositorio</option>{catalog?.available_repositories.map(r => <option key={r.id} value={r.id}>{r.name} — {r.path}</option>)}</select></label><button className="button primary" disabled={disabled || !attachment || !catalog?.available_repositories.some(r => String(r.id) === attachment)}>Vincular</button></form>
      <p className="workspace-note">Para quitar un repositorio, debe permanecer vinculado a otro espacio. No se modifican archivos ni historial Git.</p>
    </section>
    {confirmed && <section className="panel workspace-panel" role="group" aria-label="Confirmar cambio"><h3>{confirmed.action === 'delete' ? 'Eliminar espacio' : 'Quitar vínculo'}</h3><p>¿Confirmás la operación sobre {confirmed.label}? No se eliminarán archivos del disco.</p><div className="workspace-form"><button type="button" className="button" disabled={disabled} onClick={() => setConfirmation(null)}>Cancelar</button><button type="button" className="button primary" disabled={disabled} onClick={async () => { if (await onAction(confirmed.action, wid, '', confirmed.rid)) setConfirmation(null) }}>Confirmar</button></div></section>}
  </div>
}
