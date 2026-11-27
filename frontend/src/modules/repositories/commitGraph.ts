export interface GraphCommit { hash: string; parents: string[] }
export interface GraphLine {
  from: number
  to: number
  start: 'top' | 'middle'
  end: 'middle' | 'bottom'
  lane: number
  outside: boolean
}
export interface GraphRow { hash: string; lane: number; lines: GraphLine[] }

// Git provides child-before-parent topological order. Stable slots ensure that
// every line joins the same lane at the boundary between consecutive rows.
export function buildCommitGraph(commits: GraphCommit[]) {
  const visible = new Set(commits.map(c => c.hash))
  const slots: (string | null)[] = []
  const rows: GraphRow[] = []
  let width = 1
  function allocate(hash: string) {
    const empty = slots.indexOf(null)
    if (empty >= 0) { slots[empty] = hash; return empty }
    slots.push(hash)
    return slots.length - 1
  }
  for (const commit of commits) {
    const before = slots.slice()
    let lane = slots.indexOf(commit.hash)
    if (lane < 0) lane = allocate(commit.hash)
    const lines: GraphLine[] = []
    before.forEach((hash, index) => {
      if (hash === null) return
      if (index === lane && hash === commit.hash) {
        lines.push({ from: index, to: lane, start: 'top', end: 'middle', lane, outside: false })
      } else {
        lines.push({ from: index, to: index, start: 'top', end: 'bottom', lane: index, outside: !visible.has(hash) })
      }
    })
    slots[lane] = null
    for (const [i, parent] of [...new Set(commit.parents)].entries()) {
      let target = slots.indexOf(parent)
      if (target < 0) {
        if (i === 0) { slots[lane] = parent; target = lane }
        else target = allocate(parent)
      }
      lines.push({ from: lane, to: target, start: 'middle', end: 'bottom', lane: target, outside: !visible.has(parent) })
    }
    width = Math.max(width, slots.length, before.length, lane + 1)
    // Bounded UI for extremely wide, unusual histories; retain the commit list.
    if (width > 64) return { rows: [], width: 0, tooWide: true }
    rows.push({ hash: commit.hash, lane, lines })
    while (slots.length && slots[slots.length - 1] === null) slots.pop()
  }
  return { rows, width, tooWide: false }
}
