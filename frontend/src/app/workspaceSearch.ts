export type SearchSection<T extends string> = { id: T; label: string }
export type SearchRepository = { id: number; name: string; path: string }
export type WorkspaceSearchResult<T extends string> =
  | { kind: 'section'; id: T; label: string }
  | { kind: 'repository'; id: number; label: string; path: string }

function normalize(text: string) {
  return text.normalize('NFD').replace(/\p{M}/gu, '').toLocaleLowerCase('es').trim()
}

/** Search only the active workspace; no bridge calls or filesystem access. */
export function searchWorkspace<T extends string>(
  query: string,
  sections: readonly SearchSection<T>[],
  repositories: readonly SearchRepository[],
  limit = 10,
): WorkspaceSearchResult<T>[] {
  const term = normalize(query)
  if (!term || limit <= 0) return []
  const candidates: WorkspaceSearchResult<T>[] = [
    ...sections.map(({ id, label }) => ({ kind: 'section' as const, id, label })),
    ...repositories.map(({ id, name, path }) => ({ kind: 'repository' as const, id, label: name, path })),
  ]
  const rank = (entry: WorkspaceSearchResult<T>) => {
    const name = normalize(entry.label)
    if (name === term) return 0
    if (name.startsWith(term)) return 1
    if (name.includes(term)) return 2
    if (entry.kind === 'repository' && normalize(entry.path).includes(term)) return 3
    return 4
  }
  return candidates.map(entry => ({ entry, rank: rank(entry) }))
    .filter(item => item.rank < 4)
    .sort((a, b) => a.rank - b.rank)
    .slice(0, limit).map(item => item.entry)
}
