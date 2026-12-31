const assert = require('node:assert/strict')
const fs = require('node:fs')
const path = require('node:path')
const vm = require('node:vm')
const siteScript = fs.readFileSync(path.join(__dirname, 'test-kubejs/zz_ev_factory_site.js'), 'utf8')
function build(occupied) {
  const blocks = new Map(occupied)
  const commands = []
  const level = {getBlock: (x, y, z) => ({id: blocks.get([x,y,z].join(' ')) || 'minecraft:air'})}
  const server = {
    overworld: () => level,
    runCommandSilent: command => {
      const match = command.match(/^setblock (\d+) (\d+) (\d+) (.+)$/)
      assert.ok(match, command)
      const location = match.slice(1,4).join(' ')
      assert.ok(!blocks.has(location), location)
      blocks.set(location, match[4].split('[')[0])
      commands.push(match)
      return 1
    }
  }
  const globals = {}
  vm.runInNewContext(siteScript, {Java: {loadClass: () => null}, global: globals})
  return {site: globals.oddEvFactorySite, server, blocks, commands}
}
const run = build([])
run.site.shell(run.server)
assert.equal(run.blocks.get('7 242 8'), undefined, 'fourth drive must be absent for disconnect negative')
run.site.completeGrid(run.server)
// The last drive's FRONT must not face its north-side neighbor.
assert.equal(run.commands.at(-1)[4], 'ae2:drive[facing=south]')
assert.equal(run.commands.find(command => command.slice(1,4).join(' ') === '7 242 7')[4], 'ae2:drive')
const counts = Object.fromEntries([...new Set(run.blocks.values())].map(id =>
  [id, [...run.blocks.values()].filter(x => x === id).length]))
assert.equal(counts['gtceu:heatproof_machine_casing'], 10)
assert.equal(counts['gtceu:kanthal_coil_block'], 16)
for (const id of ['electric_blast_furnace', 'lv_muffler_hatch', 'hv_energy_input_hatch',
                  'auto_maintenance_hatch', 'me_input_bus', 'me_output_bus', 'me_input_hatch', 'me_output_hatch']) {
  assert.equal(counts['gtceu:' + id], 1)
}
assert.equal(counts['ae2:drive'], 4)
assert.equal(counts['ae2:creative_energy_cell'], 1)
assert.equal(run.blocks.get('8 242 8'), undefined, 'muffler exhaust must be open')
function verifyLocation(match) {
  const [x,y,z] = match.slice(1,4).map(Number)
  assert.ok(x >= 0 && x < 16)
  assert.ok(z >= 0 && z < 16)
  assert.ok(y >= 237 && y <= 243)
}
run.commands.forEach(verifyLocation)
const occupied = build([['7 238 7', 'minecraft:stone']])
assert.throws(() => occupied.site.shell(occupied.server))
assert.equal(occupied.commands.length, 0)
console.log('PASS native-pattern fixture footprint, BOM, disconnect and fail-closed preflight (static mock)')
