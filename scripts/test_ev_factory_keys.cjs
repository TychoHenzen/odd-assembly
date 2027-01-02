const assert = require('node:assert/strict')
const fs = require('node:fs')
const vm = require('node:vm')
const path = require('node:path')
const source = fs.readFileSync(path.join(__dirname, '../kubejs/server_scripts/ev_factory_measure.js'), 'utf8');

function makeFactory(kind, bad, calls) {
  function construct(value, tag) {
    calls.push({kind, id: value.id, tag})
    const id = value.id === bad ? 'wrong:key' : value.id
    return {getId: () => id}
  }
  return {of: construct}
}

// Exercise exact production key initialization with typed-registry stand-ins.
function initialize(bad) {
  const calls = [], errors = [], infos = []
  const registry = {getValue: id => ({id: String(id)}), getKey: value => value.id}
  const classes = {
    'appeng.api.stacks.AEItemKey': makeFactory('item', bad, calls),
    'appeng.api.stacks.AEFluidKey': makeFactory('fluid', bad, calls),
    'net.minecraftforge.registries.ForgeRegistries': {ITEMS: registry, FLUIDS: registry},
    'net.minecraft.resources.ResourceLocation': String,
  }
  const globals = {}
  const context = vm.createContext({
    Java: {loadClass: name => classes[name] || Object},
    global: globals, console: {info: s => infos.push(s), error: s => errors.push(s)},
  })
  const contract = fs.readFileSync(path.join(__dirname, '../kubejs/server_scripts/ev_factory_contract.js'), 'utf8')
  vm.runInContext(contract, context)
  vm.runInContext(source, context)
  const measure = globals.oddEvFactoryMeasure
  const result = measure.initialize()
  assert.equal(measure.initialize(), result)
  return {result, calls, infos, errors}
}
const valid = initialize('')
assert.equal(valid.result, true)
assert.deepEqual(valid.calls, [
  {kind: 'item', id: 'gtceu:tetrahedrite_dust', tag: null},
  {kind: 'fluid', id: 'gtceu:oxygen', tag: null},
  {kind: 'item', id: 'gtceu:cupric_oxide_dust', tag: null},
  {kind: 'item', id: 'gtceu:tiny_antimony_trioxide_dust', tag: null},
  {kind: 'fluid', id: 'gtceu:sulfur_dioxide', tag: null},
])
assert.equal(valid.errors.length, 0)
assert.equal(valid.infos.filter(s => s.includes(' KEY_VERIFIED ')).length, 5)
assert.equal(valid.infos.filter(s => s.includes(' KEYS ')).length, 1)
const invalid = initialize('gtceu:oxygen')
assert.equal(invalid.result, false)
assert.equal(invalid.calls.length, 2)
assert.equal(invalid.errors.length, 1)
assert.ok(invalid.errors[0].includes('gtceu:oxygen'))
assert.equal(invalid.infos.filter(s => s.includes(' KEYS ')).length, 0)
console.log('PASS exact-source key mapping, mismatch rejection and single initialization failure (mock)')
