import test from 'node:test'
import assert from 'node:assert/strict'
import { createNotificationStore, notificationStore, notifyResult, notifyTask } from '../src/modules/notifications/notificationStore.ts'

test('operations remain independent and report their actual completion', () => {
  let time = 100
  const store = createNotificationStore(() => time)
  let changes = 0
  const unsubscribe = store.subscribe(() => changes++)
  const first = store.start('Push', 'Repo A')
  const second = store.start('Fetch', 'Repo B')
  time = 200
  store.finish(second, 'succeeded')
  assert.equal(store.getSnapshot()[0].status, 'succeeded')
  assert.equal(store.getSnapshot()[0].finishedAt, 200)
  assert.equal(store.getSnapshot()[1].status, 'running')
  assert.equal(store.getSnapshot()[0].read, false)
  store.finish(first, 'failed')
  assert.equal(store.getSnapshot()[1].status, 'failed')
  assert.equal(changes, 4)
  unsubscribe()
  store.markRead()
  assert.equal(changes, 4)
})
test('dismiss and mark read preserve records; clearing preserves running tasks', () => {
  const store = createNotificationStore()
  const active = store.start('Clone')
  const finished = store.start('Commit')
  store.finish(finished, 'succeeded')
  store.dismissToast(finished)
  store.markRead()
  assert.equal(store.getSnapshot()[0].toast, false)
  assert.equal(store.getSnapshot()[0].read, true)
  assert.equal(store.getSnapshot().length, 2)
  store.clearCompleted()
  assert.deepEqual(store.getSnapshot().map(item => item.id), [active])
})
test('cancelled actions are not errors or unread alerts', () => {
  const store = createNotificationStore()
  const id = store.start('Register')
  store.finish(id, 'cancelled')
  store.finish(id, 'failed')
  assert.equal(store.getSnapshot()[0].status, 'cancelled')
  assert.equal(store.getSnapshot()[0].read, true)
  assert.equal(store.getSnapshot()[0].toast, false)
})
test('retention limits completed entries but never drops a running task', () => {
  const store = createNotificationStore()
  const active = store.start('Long running')
  for (let i = 0; i < 110; i++) store.finish(store.start('Commit'), 'succeeded')
  assert.equal(store.getSnapshot().length, 101)
  assert.ok(store.getSnapshot().some(item => item.id === active && item.status === 'running'))
})
test('bridge outcomes are preserved and unsuccessful or missing responses are not successes', async () => {
  const response = { ok: true, data: { id: 1 } }
  assert.equal(await notifyResult('Commit', 'Repo', async () => response), response)
  assert.equal(notificationStore.getSnapshot()[0].status, 'succeeded')
  await notifyResult('Fetch', 'Repo', async () => ({ ok: false, message: 'private raw output' }))
  assert.equal(notificationStore.getSnapshot()[0].status, 'failed')
  assert.ok(!JSON.stringify(notificationStore.getSnapshot()).includes('private raw output'))
  await notifyResult('Push', 'Repo', () => undefined)
  assert.equal(notificationStore.getSnapshot()[0].status, 'failed')
  await notifyResult('Clone', 'Repo', async () => ({ ok: true, data: {} }), result => result.data.id != null)
  assert.equal(notificationStore.getSnapshot()[0].status, 'failed')
  await notifyResult('Add', '', async () => ({ ok: true, cancelled: true }))
  assert.equal(notificationStore.getSnapshot()[0].status, 'cancelled')
})
test('grouped actions have one notification and retain original exceptions', async () => {
  const error = new Error('secret')
  const before = notificationStore.getSnapshot().length
  await assert.rejects(notifyTask('Stage batch', 'Repo', async () => { throw error }), value => value === error)
  assert.equal(notificationStore.getSnapshot().length, before + 1)
  assert.equal(notificationStore.getSnapshot()[0].status, 'failed')
  assert.ok(!JSON.stringify(notificationStore.getSnapshot()).includes('secret'))
  await assert.rejects(notifyResult('Push', 'Repo', async () => { throw error }), value => value === error)
  assert.equal(notificationStore.getSnapshot()[0].status, 'failed')
})

test('repository tasks lock by ID, not name, and respect the concurrency limit', async () => {
  const { notifyRepositoryTask } = await import('../src/modules/notifications/notificationStore.ts')
  const release = []
  const start = id => notifyRepositoryTask(id, 'Fetch', 'same name', () => new Promise(resolve => release.push(resolve)))
  const first = start(1)
  const second = start(2)
  const third = start(3)
  try {
    await assert.rejects(start(1), /este repositorio/)
    await assert.rejects(start(4), /tres tareas/)
    assert.equal(notificationStore.getSnapshot().filter(item => item.status === 'running' && item.repositoryId !== undefined).length, 3)
  } finally {
    release.forEach(resolve => resolve('done'))
    await Promise.all([first, second, third])
  }
  assert.equal(await notifyRepositoryTask(1, 'Commit', 'same name', async () => 'done'), 'done')
})
test('repository reservation is released on bridge failure', async () => {
  const { notifyRepositoryResult } = await import('../src/modules/notifications/notificationStore.ts')
  await assert.rejects(notifyRepositoryResult(5, 'Push', 'Repo', async () => { throw new Error('failed') }), /failed/)
  assert.equal(notificationStore.getSnapshot()[0].status, 'failed')
  const response = await notifyRepositoryResult(5, 'Fetch', 'Repo', async () => ({ ok: true, data: {} }))
  assert.equal(response.ok, true)
})
