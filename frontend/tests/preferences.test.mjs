import assert from 'node:assert/strict'
import test from 'node:test'
import { createPreferenceQueue, savedSelection } from '../src/modules/settings/preferences.ts'

test('selection must belong to current workspace', () => {
  assert.equal(savedSelection({ last_repository_id: 2, repositories: [{ id: 2 }] }), 2)
  assert.equal(savedSelection({ last_repository_id: 2, repositories: [{ id: 3 }] }), null)
  assert.equal(savedSelection({ repositories: [] }), null)
})

test('rapid writes execute in order', async () => {
  const queue = createPreferenceQueue()
  const values = []
  let release
  const wait = new Promise(resolve => { release = resolve })
  const first = queue.enqueue(async () => { await wait; values.push('dark') })
  const second = queue.enqueue(async () => { values.push('light') })
  assert.deepEqual(values, [])
  release()
  await Promise.all([first, second, queue.flush()])
  assert.deepEqual(values, ['dark', 'light'])
})

test('failed write does not block later preferences', async () => {
  const queue = createPreferenceQueue()
  const first = queue.enqueue(async () => { throw new Error('disk') })
  let saved = false
  const second = queue.enqueue(async () => { saved = true })
  await assert.rejects(first, /disk/)
  await second
  await queue.flush()
  assert.equal(saved, true)
})
