// Pure source tests only; neither native game output nor actual quest credit is claimed.
const assert = require('node:assert/strict')
const fs = require('node:fs')
const path = require('node:path')
const test = require('node:test')
const vm = require('node:vm')
function load(file, globals) {
  const source = fs.readFileSync(path.join(__dirname, 'test-kubejs', file), 'utf8')
  vm.runInNewContext(source, {global: globals, console: {info() {}}})
}
function edge(value, min, max) { return value === min || value === max ? 1 : 0 }
function geometryKind(tile) {
  const [x, y, z, id] = tile, boundaries = edge(x, 2, 6) + edge(y, 230, 232) + edge(z, 8, 10)
  if (boundaries >= 2) return assert.ok(id.endsWith('_frame'))
  if (boundaries === 1) return assert.ok(id.endsWith('_wall'))
  assert.ok(['pattern','crafter','speed'].some(core => id.endsWith('_' + core)))
}
function within(value, min, max) { return value >= min && value <= max }
function verifyMatrixGeometry() {
  const g = {}; load('zz_ev_headless_matrix_site.js', g)
  const tiles = g.oddEvHeadlessMatrixSite.tiles(), counts = {}, seen = {}
  for (const tile of tiles) {
    const [x, y, z, id] = tile
    assert.ok(within(x, 2, 6) && within(y, 230, 232) && within(z, 8, 10))
    const pos = `${x},${y},${z}`
    assert.ok(!seen[pos]); seen[pos] = true; counts[id] = (counts[id] || 0) + 1; geometryKind(tile)
  }
  assert.deepEqual(counts, Object.fromEntries(Object.entries({frame: 28, wall: 14, pattern: 1, crafter: 1, speed: 1})
    .map(([k, v]) => [`expatternprovider:assembler_matrix_${k}`, v])))
  assert.equal(tiles.length, 45)
}
test('native matrix geometry matches minimum 45 blocks and leaves the EBF story untouched', verifyMatrixGeometry)
function matrixPlacement(blocked = null) {
  const ids = new Set(['expatternprovider:assembler_matrix_frame','expatternprovider:assembler_matrix_wall',
    'expatternprovider:assembler_matrix_pattern','expatternprovider:assembler_matrix_crafter',
    'expatternprovider:assembler_matrix_speed','ae2:drive','ae2:1k_crafting_storage','ae2:creative_energy_cell'])
  const placed = new Map(), g = {oddEvFactorySite: {require: (ok, message) => {if (!ok) throw Error(message)}}}
  load('zz_ev_headless_matrix_site.js', g)
  const server = {overworld: () => ({getBlock: (x, y, z) => ({id: placed.get(`${x} ${y} ${z}`) || 'minecraft:air'})}),
    runCommandSilent: command => {
      const [verb, x, y, z, state] = command.split(' '), id = state.split('[')[0]
      assert.equal(verb, 'setblock')
      if (!ids.has(id) || id === blocked) return 0
      placed.set(`${x} ${y} ${z}`, id); return 1
    }}
  return {placed, setup: () => g.oddEvHeadlessMatrixSite.setup(server)}
}
test('native matrix setup uses the registered 1k CPU ID and reports rejected position', () => {
  const f = matrixPlacement(); f.setup()
  assert.equal(f.placed.size, 48); assert.equal(f.placed.get('3 230 11'), 'ae2:1k_crafting_storage')
  const blocked = matrixPlacement('ae2:1k_crafting_storage')
  assert.throws(blocked.setup, /Matrix block rejected: 3 230 11 ae2:1k_crafting_storage/)
})
function fixture() {
  const model = {progress: 0, eligible: true, phase: 'form', held: {}, began: false, purchased: false}
  const player = {server: {runCommandSilent: command => {
    const [verb, , id, count] = command.split(' ')
    model.held[id] = verb === 'give' ? Number(count) : 0
  }}}
  const globals = {oddEvFactorySite: {require: (ok, message) => {if (!ok) throw Error(message)}},
    oddEvPlayerQuest: {measure: () => ({progress: model.progress, eligible: model.eligible,
      complete: model.progress === 1})},
    oddEvFactoryNativeProbe: {phase: () => model.phase, beginOwned: () => {model.began = true}},
    oddEvPlayerShop: {inventoryCount: (player, id) => model.held[id] || 0,
      purchase: () => {model.purchased = true; model.eligible = true}}}
  vm.runInNewContext(fs.readFileSync(path.join(__dirname, '../kubejs/server_scripts/ev_factory_contract.js'),
    'utf8'), {global: globals})
  load('zz_ev_factory_player_proof.js', globals)
  return {model, player, proof: globals.oddEvPlayerProof, globals}
}
test('real-player fixture reads held output for 80 ticks before starting native World probe', () => {
  const f = fixture(); f.proof.heldStart(f.player)
  assert.deepEqual(Object.values(f.model.held), [1, 3]); assert.equal(f.proof.heldTick(f.player, 79), false)
  assert.equal(f.model.began, false); assert.equal(f.proof.heldTick(f.player, 80), true)
  assert.deepEqual(Object.values(f.model.held), [0, 0]); assert.equal(f.model.began, true)
  const bad = fixture(); bad.proof.heldStart(bad.player); bad.model.progress = 1
  assert.throws(() => bad.proof.heldTick(bad.player, 40), /Mere output possession/)
})
test('actual early and locked phases fail closed if native target is prematurely credited', () => {
  const f = fixture(); f.model.progress = 1
  for (const phase of ['manual','manual_hold','partial','blocked']) {
    f.model.phase = phase
    assert.throws(() => f.proof.beforeBank(f.player, 'complete'), /before actual eligible receipt/)
  }
  f.model.phase = 'ordinary_once'
  assert.throws(() => f.proof.beforeBank(f.player, 'locked'), /before actual eligible receipt/)
  assert.doesNotThrow(() => f.proof.beforeBank(f.player, 'complete'))
})
test('locked real-player test only invokes native shop once the banked result is still locked and uncredited', () => {
  const f = fixture(); f.model.eligible = false
  f.proof.unlockByPurchase(f.player, {eligible: false, progress: 0, complete: false})
  assert.equal(f.model.purchased, true); assert.equal(f.model.progress, 0)
  const bad = fixture()
  assert.throws(() => bad.proof.unlockByPurchase(bad.player, {eligible: false, progress: 1}), /Locked gate credited/)
  assert.equal(bad.model.purchased, false)
})
