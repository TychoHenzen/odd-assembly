// Test-only: independent native probes never replace the normal World assertions.
const assert = require('node:assert/strict')
const fs = require('node:fs')
const path = require('node:path')
const source = fs.readFileSync(path.join(__dirname, 'test-turtles.ps1'), 'utf8')
const at = value => {
  const pos = source.indexOf(value)
  assert.ok(pos >= 0, value)
  return pos
}
assert.ok(at('Confirm-FixtureReady') < at('run odd_test_ev_controllers'))
assert.ok(at('run odd_test_ev_controllers') < at('ODD_EV_CONTROLLERS (DONE|FAIL)'))
assert.ok(at('ODD_EV_CONTROLLERS (DONE|FAIL)') < at('run odd_test_ev_factory'))
assert.ok(at('run odd_test_ev_factory') < at('ODD_EV_FACTORY_TEST (DONE|FAIL)'))
assert.ok(at('ODD_EV_FACTORY_TEST (DONE|FAIL)') < at('$commands += $allDone'))
assert.ok(at('$commands += $allDone') < at('$commands += $plan.chests'))
assert.ok(at('$commands += $plan.chests') < at('foreach ($spot in $plan.ground)'))
console.log('Native World probes precede but never replace turtle/chest/ground checks.')
