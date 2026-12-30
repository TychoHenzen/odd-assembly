const fs = require('node:fs')
const vm = require('node:vm')
const assert = require('node:assert/strict')
const path = require('node:path')
const source = fs.readFileSync(path.join(__dirname,
    '../kubejs/server_scripts/spawn_boundary_claims.js'), 'utf8')
const fixture = [
    ['steam', '7EBF0F45DD8AC3F1', ['2FCE9471898CDAEC']],
    ['lv', '63AAA4E5929974CF', ['5FDB99BF4AC46050', '4B5BF7EF56706E00']],
    ['mv', '0B2EED99251D0B43', ['5B7947C7E2C15AF2', '1E4FA6C0EE6B14AB']],
    ['hv', '4C4CB97483A98CC7', ['143654CE9E56465B', '5B86DA815DD3A9A5']],
]
const collection = entries => ({
    iterator: () => {
        let i = 0
        return {hasNext: () => i < entries.length, next: () => entries[i++]}
    },
})
function chapter([name, questId, ids]) {
    const rewards = ids.map(id => ({
        getCodeString: () => id, isTeamReward: () => true,
    }))
    const quest = {
        getCodeString: () => questId, getRewards: () => collection(rewards),
    }
    return {getFilename: () => name, getQuests: () => collection([quest])}
}
function player(team, id) {
    return {
        data: {isRewardClaimed: (_, r) => team.has(r.getCodeString())},
        getClass: () => ({getMethod: () => ({invoke: () => id})}),
    }
}
function runtimeClass(name) {
    if (name.endsWith('TeamData')) return {get: p => p.data}
    const file = {getAllChapters: () => collection(fixture.map(chapter))}
    return {INSTANCE: file}
}
function create(players, initial = null) {
    let level = initial, tick
    const expansions = [], initializations = []
    const boundary = {level: () => level || 0,
        initialized: () => level !== null,
        advance: (_, target) => { expansions.push(target); level = target },
        ensure: (_, target) => { initializations.push(target); level = target },
    }
    vm.runInNewContext(source, {
        Java: {loadClass: runtimeClass},
        ServerEvents: {tick: fn => {tick = fn}},
        PlayerEvents: {loggedIn: () => {}},
        global: {oddSpawnBoundary: boundary},
    })
    const server = {players: {
        size: () => players.length, get: i => players[i],
    }}
    return {
        poll() { for (let i = 0; i < 20; ++i) tick({server}) },
        expansions, initializations,
    }
}
const team = new Set(), a = player(team, 'a'), b = player(team, 'b')
const fresh = create([a, b])
fresh.poll()
assert.deepEqual(fresh.expansions, [])
assert.deepEqual(fresh.initializations, [0])
team.add('2FCE9471898CDAEC')
fresh.poll()
assert.deepEqual(fresh.expansions, [1])
team.add('4B5BF7EF56706E00') // legacy second reward alone is sufficient
fresh.poll()
assert.deepEqual(fresh.expansions, [1, 2])
team.add('5FDB99BF4AC46050')
fresh.poll()
assert.deepEqual(fresh.expansions, [1, 2])
const upgraded = create([b])
upgraded.poll()
assert.deepEqual(upgraded.expansions, [])
assert.deepEqual(upgraded.initializations, [2])
team.add('1E4FA6C0EE6B14AB')
upgraded.poll()
assert.deepEqual(upgraded.expansions, [3])
team.add('5B86DA815DD3A9A5')
upgraded.poll()
assert.deepEqual(upgraded.expansions, [3, 4])
const reopened = create([a, b], 4)
reopened.poll()
assert.deepEqual(reopened.expansions, [])
console.log('PASS native claim observer: legacy, teammate, restart, four tiers')
