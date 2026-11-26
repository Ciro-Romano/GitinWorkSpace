export interface DiffLine {
  text: string
  kind: 'meta' | 'hunk' | 'add' | 'remove' | 'context'
  old?: number
  next?: number
}

/** Interpret unified diff positions; metadata never receives a source line number. */
export function parseDiffLines(text: string): DiffLine[] {
  let old = 0
  let next = 0
  let oldRemaining = 0
  let nextRemaining = 0
  const lines = text.split('\n')
  if (lines.at(-1) === '') lines.pop()
  return lines.map(line => {
    const hunk = /^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@/.exec(line)
    if (hunk) {
      old = Number(hunk[1]); next = Number(hunk[3])
      oldRemaining = Number(hunk[2] ?? 1); nextRemaining = Number(hunk[4] ?? 1)
      return { text: line, kind: 'hunk' }
    }
    if (line.startsWith(' ') && oldRemaining > 0 && nextRemaining > 0) {
      oldRemaining--; nextRemaining--
      return { text: line, kind: 'context', old: old++, next: next++ }
    }
    if (line.startsWith('-') && oldRemaining > 0) {
      oldRemaining--
      return { text: line, kind: 'remove', old: old++ }
    }
    if (line.startsWith('+') && nextRemaining > 0) {
      nextRemaining--
      return { text: line, kind: 'add', next: next++ }
    }
    return { text: line, kind: 'meta' }
  })
}
