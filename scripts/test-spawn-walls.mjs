import { readFileSync } from 'node:fs'
import { createContext, runInContext } from 'node:vm'
import assert from 'node:assert/strict'
function worldFixture() {
    const data = new Map([
        ['odd_spawn_boundary_level', 4],
        ['odd_spawn_boundary_center_x', 0],
        ['odd_spawn_boundary_center_z', 0],
    ])
    const fills = [], placed = [], broken = []
    const world = {hasChunkAt: () => true,
        getClass: () => ({getMethod: () => null}),
        getMinBuildHeight: () => -64, getMaxBuildHeight: () => 320}
    const server = {overworld: () => world, persistentData: {
        contains: key => data.has(key), getInt: key => data.get(key) || 0,
        putInt: (key, value) => data.set(key, value),
    }, runCommandSilent: text => fills.push(text)}
    const global = {}
    const context = createContext({global, Java: {
        loadClass: name => name.endsWith('Integer') ? {TYPE: 'int'} : class {},
    }, BlockEvents: {
        placed: cb => placed.push(cb), broken: cb => broken.push(cb),
    }})
    for (const name of ['', '_walls']) runInContext(source(name), context)
    const boundary = global.oddSpawnBoundary
    return {data, fills, server, boundary, placed, broken}
}
function parseFill(command) {
    const bits = command.split(' ')
    const [x1, y1, z1, x2, y2, z2] = bits.slice(5, 11).map(Number)
    const volume = (x2-x1+1)*(y2-y1+1)*(z2-z1+1)
    assert(volume > 0 && volume <= 32768, command)
    return {edge: [x1, z1, x2, z2].join(','), y1, y2, block: bits[11]}
}
function expectPerimeter(commands, radius, block) {
    const low = -radius * 16 - 1, high = (radius + 1) * 16
    const edges = [[low,low,low,high], [high,low,high,high],
        [low+1,low,high-1,low], [low+1,high,high-1,high]]
    const fills = commands.map(parseFill)
    for (const edge of edges) {
        const slices = fills.filter(f => f.edge === edge.join(','))
        let next = -64
        for (const f of slices) {
            assert.equal(f.block, block)
            assert.equal(f.y1, next)
            next = f.y2 + 1
        }
        assert.equal(next, 320, edge.join(','))
    }
    assert(fills.every(f => edges.some(e => e.join(',') === f.edge)))
}
function expectGuard(fixture, hook, x, id, denied) {
    let cancelled = false
    hook[0]({level: {dimension: 'minecraft:overworld'},
        player: {server: fixture.server, isCreative: () => false},
        block: {pos: {x, z: 8}, id}, cancel: () => { cancelled = true }})
    assert.equal(cancelled, denied, 'guard x=' + x + ' block=' + id)
}
const f = worldFixture()
assert.equal(f.boundary.level(f.server), 4)
assert.equal(f.boundary.advance(f.server, 5), true)
assert.equal(f.data.get('odd_spawn_boundary_level'), 5)
assert.equal(f.fills.length, 20)
expectPerimeter(f.fills.slice(0,12), 5, 'compactmachines:wall')
expectPerimeter(f.fills.slice(12), 4, 'air')
assert.equal(f.boundary.advance(f.server, 5), false)
assert.equal(f.fills.length, 20)
expectGuard(f, f.placed, 95, 'minecraft:dirt', false)
expectGuard(f, f.placed, 97, 'minecraft:dirt', true)
expectGuard(f, f.broken, 80, 'minecraft:dirt', false)
expectGuard(f, f.broken, 96, 'compactmachines:wall', true)
const reopened = worldFixture()
reopened.data.set('odd_spawn_boundary_level', 5)
reopened.boundary.ensure(reopened.server, 5)
assert.equal(reopened.fills.length, 12)
expectPerimeter(reopened.fills, 5, 'compactmachines:wall')
assert.equal(reopened.boundary.level(reopened.server), 5)
console.log('PASS EV 121-chunk walls, fill limit, guard and restart')

function source(name) {
    const file = '../kubejs/server_scripts/spawn_boundary' + name + '.js'
    return readFileSync(new URL(file, import.meta.url), 'utf8')
}
