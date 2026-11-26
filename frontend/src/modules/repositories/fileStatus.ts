export type FileArea = 'staged' | 'unstaged'

const conflictCodes = new Set(['DD', 'AU', 'UD', 'UA', 'DU', 'AA', 'UU'])

export function fileStatus(code: string, area: FileArea): { label: string; tone: string } {
  if (conflictCodes.has(code)) return { label: 'Conflicto', tone: 'deleted' }
  const letter = code[area === 'staged' ? 0 : 1]
  switch (letter) {
    case 'M': return { label: 'Modificado', tone: 'modified' }
    case 'A': return { label: 'Agregado', tone: 'added' }
    case 'D': return { label: 'Eliminado', tone: 'deleted' }
    case '?': return { label: 'Nuevo', tone: 'added' }
    case 'R': return { label: 'Renombrado', tone: 'modified' }
    case 'C': return { label: 'Copiado', tone: 'added' }
    case 'T': return { label: 'Tipo cambiado', tone: 'modified' }
    case '!': return { label: 'Ignorado', tone: 'neutral' }
    case ' ': return { label: 'Sin cambios', tone: 'neutral' }
    default: return { label: 'Desconocido', tone: 'neutral' }
  }
}

export function describeFileStatus(code: string): string {
  if (code === '??' || code === '!!' || conflictCodes.has(code)) return fileStatus(code, 'unstaged').label
  return [
    code[0] !== ' ' ? `${fileStatus(code, 'staged').label} · Preparado` : '',
    code[1] !== ' ' ? `${fileStatus(code, 'unstaged').label} · Sin preparar` : '',
  ].filter(Boolean).join(' / ') || 'Sin cambios'
}
