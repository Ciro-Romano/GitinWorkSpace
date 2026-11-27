import test from 'node:test'
import assert from 'node:assert/strict'
import { buildCommitGraph } from '../src/modules/repositories/commitGraph.ts'
const c = (hash, ...parents) => ({ hash, parents })

test('linear history occupies one lane', () => {
  const result = buildCommitGraph([c('c', 'b'), c('b', 'a'), c('a')])
  assert.equal(result.width, 1)
  assert.deepEqual(result.rows.map(row => row.lane), [0, 0, 0])
  assert.equal(result.rows[2].lines.length, 1)
})
test('merge splits and rejoins only at real common parent', () => {
  const result = buildCommitGraph([c('m', 'b', 'c'), c('c', 'a'), c('b', 'a'), c('a')])
  assert.equal(result.width, 2)
  assert.deepEqual(result.rows.map(row => row.lane), [0, 1, 0, 1])
  const join = result.rows[2].lines.find(line => line.start === 'middle')
  assert.equal(join.to, 1)
  assert.equal(result.rows[3].lines.length, 1)
})
test('disconnected root does not connect to an unrelated commit', () => {
  const result = buildCommitGraph([c('a'), c('b')])
  assert.deepEqual(result.rows.map(row => row.lines.length), [0, 0])
})
test('missing parent has a dashed continuation', () => {
  const result = buildCommitGraph([c('a', 'not-loaded'), c('b')])
  assert.equal(result.rows[0].lines[0].outside, true)
  assert.equal(result.rows[1].lines[0].outside, true)
  assert.notEqual(result.rows[0].lane, result.rows[1].lane)
})
test('wide histories fall back to a list', () => {
  assert.equal(buildCommitGraph([c('merge', ...Array.from({ length: 65 }, (_, i) => String(i)))]).tooWide, true)
})
