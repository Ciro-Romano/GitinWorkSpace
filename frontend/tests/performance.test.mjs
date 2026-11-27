import test from 'node:test'
import assert from 'node:assert/strict'
import { parseDiffLines, parseDiffPreview } from '../src/modules/repositories/diffLines.ts'
import { createQueryScheduler } from '../src/modules/operations/queryScheduler.ts'

const flush = async () => { await Promise.resolve(); await Promise.resolve() }

test('preview preserves line numbering and exact prefix of a unified diff', () => {
  const text = 'diff --git a/x b/x\n@@ -10,2 +20,2 @@\n-old\n+new\n same\n'
  const result = parseDiffPreview(text, 4)
  assert.deepEqual(result.lines, parseDiffLines(text).slice(0, 4))
  assert.equal(result.truncated, true)
  assert.equal(result.lines[2].old, 10)
  assert.equal(result.lines[3].next, 20)
})
test('preview respects exact boundaries, trailing newlines and empty input', () => {
  for (const text of ['', 'one', 'one\n', 'one\n\n', '\n\n', 'one\ntwo']) {
    for (const limit of [1, 2, 3]) {
      const all = parseDiffLines(text)
      assert.deepEqual(parseDiffPreview(text, limit), { lines: all.slice(0, limit), truncated: all.length > limit })
    }
  }
})
test('large diff allocates at most 5000 display rows', () => {
  const result = parseDiffPreview('line\n'.repeat(100000))
  assert.equal(result.lines.length, 5000)
  assert.equal(result.truncated, true)
})
test('rapid search changes cancel pending requests before dispatch', async t => {
  t.mock.timers.enable({ apis: ['setTimeout'] })
  const queries = []
  const search = query => createQueryScheduler(async () => { queries.push(query) }, () => true, 300, null)
  let scheduler = search('c')
  t.mock.timers.tick(100)
  scheduler.dispose()
  scheduler = search('co')
  t.mock.timers.tick(100)
  scheduler.dispose()
  scheduler = search('commit')
  t.mock.timers.tick(299)
  assert.deepEqual(queries, [])
  t.mock.timers.tick(1)
  await flush()
  assert.deepEqual(queries, ['commit'])
  scheduler.dispose()
})
test('polling waits for the previous response, then uses the full interval', async t => {
  t.mock.timers.enable({ apis: ['setTimeout'] })
  let calls = 0
  let resolve
  const scheduler = createQueryScheduler(() => { calls++; return new Promise(r => { resolve = r }) }, () => true, 0, 5000)
  t.mock.timers.tick(1)
  assert.equal(calls, 1)
  t.mock.timers.tick(20000)
  scheduler.visibilityChanged()
  assert.equal(calls, 1)
  resolve()
  await flush()
  t.mock.timers.tick(4999)
  assert.equal(calls, 1)
  t.mock.timers.tick(1)
  assert.equal(calls, 2)
  scheduler.dispose()
  resolve()
  await flush()
  t.mock.timers.tick(10000)
  assert.equal(calls, 2)
})
test('hidden document suspends polling and visibility resumes exactly once', async t => {
  t.mock.timers.enable({ apis: ['setTimeout'] })
  let visible = false
  let calls = 0
  const scheduler = createQueryScheduler(async () => { calls++ }, () => visible, 0, 5000)
  t.mock.timers.tick(10000)
  assert.equal(calls, 0)
  visible = true
  scheduler.visibilityChanged()
  await flush()
  assert.equal(calls, 1)
  visible = false
  scheduler.visibilityChanged()
  t.mock.timers.tick(20000)
  assert.equal(calls, 1)
  visible = true
  scheduler.visibilityChanged()
  await flush()
  assert.equal(calls, 2)
  scheduler.dispose()
  t.mock.timers.tick(10000)
  assert.equal(calls, 2)
})
