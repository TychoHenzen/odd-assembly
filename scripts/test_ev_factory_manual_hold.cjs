const assert = require('node:assert/strict')
const fs = require('node:fs')
const path = require('node:path')
const vm = require('node:vm')
const root = path.join(__dirname, '..')
const g = {}
const context = vm.createContext({global: g})
for (const file of ['kubejs/server_scripts/ev_factory_contract.js', 'kubejs/server_scripts/ev_factory_proof.js',
  'scripts/test-kubejs/zz_ev_factory_io_batch.js', 'scripts/test-kubejs/zz_ev_factory_phase_setup.js']) {
  vm.runInContext(fs.readFileSync(path.join(root, file), 'utf8'), context)
}
const spec = g.oddEvFactoryBatch
const baseline = {dust: 0, oxygen: 0, stockDust: 0, stockOxygen: 0, oxide: 0, antimony: 0, sulfur: 0,
  bufferOxide: 0, bufferAntimony: 0, bufferSulfur: 0}
const held = {...baseline}, markers = [], state = {age: 20, keys: {}}
let next = 'manual', working = false, checks = 0
for (const name of [...Object.keys(spec.outputs), ...Object.keys(spec.inputs)]) state.keys[name] = name
const need = (ok, message) => assert.ok(ok, message)
const io = {...g.oddEvFactoryFixtureBatch,
  insert: (_, key, amount) => {held[key] += amount},
  extract: (_, key, amount) => {held[key] -= amount},
  checkOutputCells: (_, count) => {
    checks++; for (const [name, entry] of Object.entries(spec.outputs)) assert.equal(held[name], entry.amount * count)
  },
  stockTargets: () => {}}
const machine = {getRecipeLogic: () => ({isWorking: () => working, setWorkingEnabled: value => {working = value}})}
function run(phase) {
  const values = {...held}
  g.oddEvFactoryPhases[phase]({state, values, io, require: need, machine, connection: {}, probe: g.oddEvFactoryProof,
    counts: expected => {for (const [name, value] of Object.entries(expected)) assert.equal(values[name], value)},
    next: value => {next = value}, marker: value => markers.push(value)})
}
run('manual')
assert.equal(next, 'manual_hold')
for (let age = 1; age < 40; age++) {
  state.age = age; run('manual_hold')
  assert.equal(next, 'manual_hold')
  assert.equal(working, false)
  assert.equal(markers.length, 0)
}
state.age = 40; run('manual_hold')
assert.equal(checks, 40)
assert.equal(next, 'partial')
assert.equal(working, true)
assert.deepEqual(markers, ['MANUAL_DEPOSIT_NEGATIVE_ALL3'])
assert.equal(held.oxide, 0); assert.equal(held.antimony, 0); assert.equal(held.sulfur, 0)
assert.equal(held.dust, 1); assert.equal(held.oxygen, 0)
assert.equal(state.manualAttempt.invalid, true)
console.log('PASS actual-source 40-tick manual hold, all three outputs, no witness, extraction and next phase')
