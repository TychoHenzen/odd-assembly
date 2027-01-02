const assert = require('node:assert/strict')
const fs = require('node:fs')
const path = require('node:path')
const vm = require('node:vm')

const globals = {}, context = vm.createContext({global: globals})
for (const name of ['ev_factory_contract.js', 'ev_factory_proof.js']) {
  vm.runInContext(fs.readFileSync(path.join(__dirname, '../kubejs/server_scripts', name), 'utf8'), context)
}
const advance = globals.oddEvFactoryProof.advance
const baseline = {dust: 1, oxygen: 3000, oxide: 8, antimony: 12, sulfur: 6000,
  stockDust: 0, stockOxygen: 0, bufferOxide: 0, bufferAntimony: 0, bufferSulfur: 0}
const stock = {...baseline, dust: 0, oxygen: 0, stockDust: 1, stockOxygen: 3000}
const consumed = {...stock, stockDust: 0, stockOxygen: 0}
const pending = {...consumed, bufferOxide: 1, bufferAntimony: 3, bufferSulfur: 2000}
const output = {...consumed, oxide: 9, antimony: 15, sulfur: 8000}
function fresh() { return {baseline, receipts: {}} }
function verifyInput(attempt) {
  assert.equal(advance(attempt, stock, false), false)
  assert.equal(advance(attempt, consumed, true), false)
  assert.equal(attempt.inputConsumed, true)
}
function blocked(attempt) {
  verifyInput(attempt)
  assert.equal(advance(attempt, pending, false), false)
  assert.ok(Object.values(attempt.receipts).every(receipt => receipt.pending && !receipt.banked))
}
function negative(label, inputs) {
  const attempt = fresh()
  verifyInput(attempt)
  for (const values of inputs) assert.equal(advance(attempt, values, false), false, label)
  assert.equal(attempt.invalid, true, label)
}
const preExisting = fresh()
assert.equal(advance(preExisting, output, true), false)
assert.equal(preExisting.invalid, true)
const delayed = fresh()
blocked(delayed)
assert.equal(advance(delayed, pending, false), false)
assert.equal(advance(delayed, output, false), true)
const independent = fresh()
verifyInput(independent)
assert.equal(advance(independent, {...consumed, bufferOxide: 1}, false), false)
assert.equal(advance(independent, {...consumed, oxide: 9, bufferAntimony: 3}, false), false)
const partial = {...consumed, oxide: 9, antimony: 13, bufferAntimony: 2, bufferSulfur: 2000}
assert.equal(advance(independent, partial, false), false)
assert.equal(advance(independent, output, false), true)
assert.ok(Object.values(independent.receipts).every(receipt => receipt.banked))
const stillRunning = fresh()
blocked(stillRunning)
assert.equal(advance(stillRunning, output, true), false)
assert.equal(advance(stillRunning, output, false), true)
const missing = fresh()
blocked(missing)
assert.equal(advance(missing, {...output, antimony: 12, bufferAntimony: 3}, false), false)
negative('direct deposit all3', [output])
negative('missing item and drained buffer', [pending, {...output, antimony: 12}])
negative('wrong item aggregate four', [pending, {...output, oxide: 12, antimony: 12}])
negative('extra oxide', [pending, {...output, oxide: 10}])
negative('extra input', [{...pending, dust: -1}])
negative('postdrain deposit', [pending, consumed, output])
negative('manual addition while pending', [pending, {...pending, oxide: 9}])
negative('decremented bank', [pending, {...output, bufferSulfur: 2000, sulfur: 6000}, {...output, oxide: 8}])
const noFluid = fresh()
assert.equal(advance(noFluid, {...stock, stockOxygen: 2999, oxygen: 1}, false), false)
assert.equal(advance(noFluid, consumed, true), false)
assert.equal(noFluid.inputConsumed, undefined)
const wrongRecipe = fresh()
assert.equal(advance(wrongRecipe, stock, false), false)
assert.equal(advance(wrongRecipe, consumed, false), false)
assert.equal(advance(wrongRecipe, pending, false), false)
assert.equal(wrongRecipe.invalid, true)
console.log('PASS actual-source three-receipt scenarios (not native gameplay evidence)')

const tokens = new Map(), progress = new Map()
const data = team => ({teamData: () => ({getTeamId: () => team}),
  getProgress: () => progress.get(team) || 0, setProgress: value => progress.set(team, value)})
let tick, credit
const bindings = {bind: callback => { credit = callback }}
globals.oddEvFactoryBinding = bindings
globals.oddEvFactoryMeasure = {initialize: () => true}
Object.assign(context, {console, BlockEvents: {placed: () => {}, rightClicked: () => {}},
  ServerEvents: {tick: callback => { tick = callback }}})
vm.runInContext(fs.readFileSync(path.join(__dirname, '../kubejs/server_scripts/ev_factory.js'), 'utf8'), context)
const persistentData = {getBoolean: key => tokens.get(key) === true, remove: key => tokens.delete(key)}
for (let i = 0; i < 20; i++) tick({server: {persistentData}})
tokens.set('odd_ev_factory_banked_owner', true)
credit(data('owner'))
assert.equal(progress.get('owner'), undefined)
const current = globals.oddEvFactoryBatch.witnessPrefix + 'owner'
tokens.set(current, true)
credit(data('visitor'))
assert.equal(progress.get('visitor'), undefined)
credit(data('owner'))
assert.equal(progress.get('owner'), 1)
assert.equal(tokens.has(current), false)
credit(data('owner'))
assert.equal(progress.get('owner'), 1)
console.log('PASS versioned earned witness, visitor denial and existing progress')
