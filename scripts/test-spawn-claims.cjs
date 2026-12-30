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
    ['ev', '516C151CB81E4F57', ['457E605B6105C211', '55A609D45B50B100']],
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
function pollExpansions(runtime, expected) {
    runtime.poll()
    assert.deepEqual(runtime.expansions, expected)
}
function claim(runtime, team, id, expected) {
    team.add(id)
    pollExpansions(runtime, expected)
}
const team = new Set(), a = player(team, 'a'), b = player(team, 'b')
const fresh = create([a, b])
pollExpansions(fresh, [])
assert.deepEqual(fresh.initializations, [0])
claim(fresh, team, '2FCE9471898CDAEC', [1])
// Legacy second reward alone is sufficient.
claim(fresh, team, '4B5BF7EF56706E00', [1, 2])
claim(fresh, team, '5FDB99BF4AC46050', [1, 2])
const upgraded = create([b])
pollExpansions(upgraded, [])
assert.deepEqual(upgraded.initializations, [2])
claim(upgraded, team, '1E4FA6C0EE6B14AB', [3])
claim(upgraded, team, '5B86DA815DD3A9A5', [3, 4])
const reopened = create([a, b], 4)
reopened.poll()
claim(reopened, team, '382DE875C7DD0200', []) // Miner reward is not EV.
claim(reopened, team, '55A609D45B50B100', []) // Steel is not EV trigger.
claim(reopened, team, '457E605B6105C211', [5])
pollExpansions(reopened, [5])
const persisted = create([b], 5)
pollExpansions(persisted, [])
const evLegacy = create([b])
evLegacy.poll()
assert.deepEqual(evLegacy.initializations, [5])
assert.deepEqual(evLegacy.expansions, [])
const reverseTeam = new Set(), reversePlayer = player(reverseTeam, 'reverse')
const reverse = create([reversePlayer], 4)
claim(reverse, reverseTeam, '457E605B6105C211', [5])
claim(reverse, reverseTeam, '55A609D45B50B100', [5])
const reverseRestart = create([reversePlayer], 5)
pollExpansions(reverseRestart, [])
