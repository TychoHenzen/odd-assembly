const assert = require('node:assert/strict')
const fs = require('node:fs')
const path = require('node:path')
const vm = require('node:vm')

// Execute the actual production transition function (no Java or game objects).
const source = fs.readFileSync(path.join(__dirname, '../kubejs/server_scripts/ev_factory.js'), 'utf8')
const start = source.indexOf('  function advance(')
const end = source.indexOf('\n  // Read-only native measurements', start)
const advance = vm.runInNewContext('(' + source.slice(start, end).trim() + ')')
const baseline = {dust: 4, hydrogen: 3000, titanium: 8, acid: 6000,
  stockDust: 0, stockHydrogen: 0, bufferTitanium: 0, bufferAcid: 0}
const stock = {...baseline, dust: 0, hydrogen: 0, stockDust: 4, stockHydrogen: 3000}
const consumed = {...stock, stockDust: 0, stockHydrogen: 0}
const output = {...consumed, titanium: 9, acid: 9000}
function fresh() {
  return {baseline, inputStocked: false, inputConsumed: false,
    itemPending: false, fluidPending: false, itemBanked: false, fluidBanked: false}
}
function verifyInput(attempt) {
  assert.equal(advance(attempt, stock, false), false)
  assert.equal(advance(attempt, consumed, true), false)
  assert.equal(attempt.inputConsumed, true)
}
const preExisting = fresh()
assert.equal(advance(preExisting, output, true), false)
const manualOutput = fresh()
verifyInput(manualOutput)
assert.equal(advance(manualOutput, output, false), false)
const delayed = fresh()
verifyInput(delayed)
assert.equal(advance(delayed, {...consumed, bufferTitanium: 1, bufferAcid: 3000}, false), false)
assert.equal(advance(delayed, {...consumed, bufferTitanium: 1, bufferAcid: 3000}, false), false)
assert.equal(advance(delayed, output, false), true)
const independent = fresh()
verifyInput(independent)
assert.equal(advance(independent, {...consumed, bufferTitanium: 1}, false), false)
assert.equal(advance(independent, {...consumed, titanium: 9, bufferAcid: 3000}, false), false)
assert.equal(advance(independent, output, false), true)
const wrongRecipe = fresh()
assert.equal(advance(wrongRecipe, stock, false), false)
assert.equal(advance(wrongRecipe, consumed, false), false)
assert.equal(advance(wrongRecipe, {...consumed, bufferTitanium: 1, bufferAcid: 3000}, false), false)
assert.equal(advance(wrongRecipe, output, false), false)
const excess = fresh()
verifyInput(excess)
assert.equal(advance(excess, {...consumed, bufferTitanium: 1, bufferAcid: 3000}, false), false)
assert.equal(advance(excess, {...output, titanium: 10}, false), false)
const postDrainDeposit = fresh()
verifyInput(postDrainDeposit)
assert.equal(advance(postDrainDeposit, {...consumed, bufferTitanium: 1, bufferAcid: 3000}, false), false)
assert.equal(advance(postDrainDeposit, consumed, false), false)
assert.equal(postDrainDeposit.invalid, true)
assert.equal(advance(postDrainDeposit, output, false), false)
const secondBaseline = {...baseline, titanium: 1, acid: 3000}
const secondStock = {...secondBaseline, dust: 0, hydrogen: 0, stockDust: 4, stockHydrogen: 3000}
const secondConsumed = {...secondStock, stockDust: 0, stockHydrogen: 0}
const ordinary = {...fresh(), baseline: secondBaseline}
assert.equal(advance(ordinary, secondStock, false), false)
assert.equal(advance(ordinary, secondConsumed, true), false)
assert.equal(advance(ordinary, {...secondConsumed, bufferAcid: 3000}, false), false)
assert.equal(advance(ordinary, {...secondConsumed, acid: 6000, bufferTitanium: 1}, false), false)
assert.equal(advance(ordinary, {...secondConsumed, acid: 6000, titanium: 2}, false), true)
const missed = {...fresh(), baseline: secondBaseline}
assert.equal(advance(missed, secondStock, false), false)
assert.equal(advance(missed, secondConsumed, true), false)
assert.equal(advance(missed, {...secondConsumed, acid: 6000, titanium: 2}, false), false)
console.log('PASS nine actual-source transition scenarios (not native gameplay evidence)')
