/** Schedule a query without overlapping polls or starting hidden-window work. */
export function createQueryScheduler(
  load: () => Promise<void>,
  visible: () => boolean,
  delay: number,
  interval: number | null,
) {
  let timer: ReturnType<typeof setTimeout> | undefined
  let pending = false
  let disposed = false

  function clear() {
    if (timer !== undefined) clearTimeout(timer)
    timer = undefined
  }
  function schedule(ms: number) {
    clear()
    if (!disposed) timer = setTimeout(() => { timer = undefined; void run() }, ms)
  }
  async function run() {
    if (disposed || pending || !visible()) return
    pending = true
    try { await load() }
    finally {
      pending = false
      if (!disposed && interval !== null && visible()) schedule(interval)
    }
  }
  schedule(delay)
  return {
    visibilityChanged() {
      if (disposed || interval === null) return
      clear()
      if (visible()) void run()
    },
    dispose() { disposed = true; clear() },
  }
}
