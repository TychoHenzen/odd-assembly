const fs = require('node:fs')
const vm = require('node:vm')
const assert = require('node:assert/strict')
const path = require('node:path')
const commands = {}, events = {}, saved = {}, messages = []
let players = 0
const data = {
    contains: key => Object.hasOwn(saved, key),
    getInt: key => saved[key] || 0,
    putInt: (key, value) => { saved[key] = value },
    getClass: () => ({getMethod: name => ({invoke: (_, args) => {
        assert.equal(name, 'm_128473_')
        delete saved[args[0]]
    }})}),
}
const server = {persistentData: data, players: {size: () => players}}
function literal(name) {
    const result = {name}
    result.requires = check => { result.check = check; return result }
    result.executes = run => { result.run = run; return result }
    return result
}
const registry = {commands: {literal},
    register: command => { commands[command.name] = command }}
const context = {
    BlockEvents: {placed: f => { events.place = f },
        broken: f => { events.break = f }},
    ServerEvents: {commandRegistry: f => f(registry)},
    Java: {loadClass: () => ({})}, global: {},
    console: {info: text => messages.push(text)},
}
function load(name) {
    const content = fs.readFileSync(path.join(__dirname, name), 'utf8')
    vm.runInNewContext(content, context)
}
load('../kubejs/server_scripts/spawn_boundary.js')
load('test-kubejs/zz_turtle_area.js')
const source = {server}
const getCommand = name => commands['odd_test_turtle_area_' + name]
const run = name => getCommand(name).run({source})
const player = {server, isCreative: () => false}
function cancelled(action, {x, z, id = 'minecraft:cobblestone'}) {
    let denied = false
    events[action]({level: {dimension: 'minecraft:overworld'}, player,
        block: {id, pos: {x, z}}, cancel: () => { denied = true }})
    return denied
}
const keys = ['odd_spawn_boundary_center_x', 'odd_spawn_boundary_center_z',
    'odd_spawn_boundary_level']
function checkArea([group, center, radius, min, max]) {
    assert.equal(run(group), 1)
    assert.deepEqual(keys.map(key => saved[key]), [center, 250, radius])
    for (const x of [min, max]) {
        assert.equal(cancelled('place', {x, z: 4000}), false)
        assert.equal(cancelled('break', {x, z: 4015}), false)
    }
    const outside = {x: (center + radius + 1) * 16, z: 4000}
    assert.equal(cancelled('place', outside), true)
    assert.equal(cancelled('break', outside), true)
    const wall = {x: min, z: 4000, id: 'compactmachines:wall'}
    assert.equal(cancelled('break', wall), true)
    assert.equal(run('restore'), 1)
    assert.deepEqual(saved, {})
}
const areas = [['basic', 250, 1, 4000, 4031],
    ['fields', 255, 4, 4032, 4159], ['world', 253, 2, 4032, 4095]]
areas.forEach(checkArea)
function checkRestore() {
    keys.forEach((key, index) => data.putInt(key, [0, 0, 2][index]))
    run('basic')
    assert.throws(() => run('world'), /idle disposable/)
    run('restore')
    assert.deepEqual(keys.map(key => saved[key]), [0, 0, 2])
}
checkRestore()
players = 1
assert.throws(() => run('basic'), /idle disposable/)
assert.equal(getCommand('basic').check({hasPermission: n => n <= 2}), false)
assert.equal(messages.filter(line => line.includes('RESTORED')).length, 4)
console.log('PASS turtle fixture bounded areas, actual spawn guard and restore')
