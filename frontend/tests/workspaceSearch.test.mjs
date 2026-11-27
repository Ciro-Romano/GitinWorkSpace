import test from 'node:test'
import assert from 'node:assert/strict'
import { searchWorkspace } from '../src/app/workspaceSearch.ts'

const sections = [{ id: 'settings', label: 'Configuración' }, { id: 'repositories', label: 'Repositorios' }]
const repos = [{ id: 7, name: 'GitinWorkSpace', path: 'C:\\Projects\\GitinWorkSpace' }, { id: 8, name: 'Configuración del entorno', path: 'C:\\dev\\tools' }]

test('search ignores case, accents and outer whitespace', () => {
  assert.equal(searchWorkspace(' CONFIGURACION ', sections, repos)[0].id, 'settings')
})
test('finds repositories by name and path without changing the catalog', () => {
  assert.deepEqual(searchWorkspace('gitin', sections, repos), [{ kind: 'repository', id: 7, label: repos[0].name, path: repos[0].path }])
  assert.equal(searchWorkspace('dev\\tools', sections, repos)[0].id, 8)
  assert.equal(repos.length, 2)
})
test('exact name precedes prefix and substring matches', () => {
  assert.deepEqual(searchWorkspace('configuración', sections, repos).map(item => item.id), ['settings', 8])
  assert.equal(searchWorkspace('entorno', sections, repos)[0].id, 8)
})
test('empty queries and unknown queries do not produce results', () => {
  assert.deepEqual(searchWorkspace('   ', sections, repos), [])
  assert.deepEqual(searchWorkspace('missing', sections, repos), [])
})
test('limits output and only searches repositories supplied by the workspace', () => {
  assert.equal(searchWorkspace('configuracion', sections, repos, 1).length, 1)
  assert.deepEqual(searchWorkspace('gitin', sections, []), [])
  assert.deepEqual(searchWorkspace('gitin', sections, repos, 0), [])
})
