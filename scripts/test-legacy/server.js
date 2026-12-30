(() => {
const Quests = Java.loadClass('dev.ftb.mods.ftbquests.quest.ServerQuestFile');
const TeamData = Java.loadClass('dev.ftb.mods.ftbquests.quest.TeamData');
const SkyblockData = Java.loadClass(
    'de.melanx.skyblockbuilder.data.SkyblockSavedData');
const state = {};
const channel = 'odd_legacy_probe';
const questId = '63AAA4E5929974CF';
function find(list, code) {
    let item;
    for (let i = 0; i < list.size(); i++) {
        item = list.get(i);
        if (String(item.getCodeString()) === code) return item;
    }
    throw new Error('missing quest/reward ' + code);
}
function rewards() {
    const chapters = Quests.INSTANCE.getAllChapters();
    let chapter;
    for (let i = 0; i < chapters.size(); i++) {
        chapter = chapters.get(i);
        if (String(chapter.getFilename()) === 'lv') break;
    }
    const quest = find(chapter.getQuests(), questId);
    return [find(quest.getRewards(), '5FDB99BF4AC46050'),
        find(quest.getRewards(), '4B5BF7EF56706E00')];
}
function inspect(player) {
    const data = TeamData.get(player);
    const uuid = player.getClass().getMethod('m_20148_', []).invoke(player, []);
    const selected = rewards();
    if (!selected.every(r => String(r.isTeamReward()) === "true")) {
        throw new Error("not team rewards");
    }
    const claimed = selected.map(r => data.isRewardClaimed(uuid, r));
    const coins = ['odd:steel_coin', 'odd:bronze_coin'].map(id =>
        player.inventory.count(Ingredient.of(id)));
    return [claimed[0], claimed[1], coins[0], coins[1]];
}
const modes = {
    'old-partial': [[false, false, 0, 0], [false, true, 0, 7]],
    'old-control': [[false, false, 0, 0], [false, false, 0, 0]],
    'new-partial': [[false, true, 0, 7], [true, true, 4, 7]],
    'new-control': [[false, false, 0, 0], [false, false, 0, 0]],
    restart: [[true, true, 4, 7], [true, true, 4, 7]],
};
function requireState(player, expected) {
    const actual = inspect(player);
    // Native Rhino Java wrappers can stringify as objects in JSON.
    if (!actual.every((value, i) => String(value) === String(expected[i]))) {
        throw new Error('claim/balance ' + actual + ' expected ' + expected);
    }
}
function oldSample(player) {
    const spawn = SkyblockData.get(player.server.overworld()).getSpawn();
    const center = spawn.getIsland().getCenter();
    return [Math.floor(center.x / 16) * 16 - 1,
        Math.floor(player.getY()) + 6, Math.floor(center.z / 16) * 16 + 8];
}
function checkSample(player, at) {
    const world = player.server.overworld();
    if (String(world.getBlock(at[0], at[1], at[2]).id) !== 'minecraft:stone') {
        throw new Error('old inner-line fixture missing at ' + at);
    }
}
function stageOld(player, mode) {
    if (global.oddSpawnBoundary) throw new Error('not old protected pack');
    if (mode === 'old-partial') {
        state.sample = oldSample(player);
        const command = 'execute in minecraft:overworld run setblock ' +
            state.sample.join(' ') + ' minecraft:stone';
        player.server.runCommandSilent(command);
        checkSample(player, state.sample);
        console.info('ODD_LEGACY SAMPLE ' + state.sample.join(' '));
    }
    player.server.runCommandSilent(
        'ftbquests change_progress OddTester complete ' + questId);
}
function verifyWalls(player, radius) {
    const data = player.server.persistentData;
    const x = data.getInt('odd_spawn_boundary_center_x') * 16;
    const z = data.getInt('odd_spawn_boundary_center_z') * 16;
    const y = Math.floor(player.getY());
    const low = -radius * 16 - 1, high = (radius + 1) * 16;
    const samples = [[x + 8, y, z + high], [x + low, y, z + 8],
        [x + 8, y, z + low], [x + high, y, z + 8]];
    const world = player.server.overworld();
    if (!samples.every(at =>
        String(world.getBlock(at[0], at[1], at[2]).id) === 'compactmachines:wall')) {
        throw new Error('incomplete wall ring ' + radius);
    }
}
function checkBoundary(player, mode) {
    const data = player.server.persistentData;
    const level = mode === 'new-control' ? 0 : 2;
    const key = 'odd_spawn_boundary_level';
    if (!global.oddSpawnBoundary || !data.contains(key) ||
        data.getInt(key) !== level) throw new Error('incorrect migrated radius');
    verifyWalls(player, level);
    if (level === 2) checkSample(player, state.sample);
}
function start(player, input) {
    state.mode = String(input[0]);
    state.sample = input.slice(1);
    requireState(player, modes[state.mode][0]);
    if (state.mode.startsWith('old-')) stageOld(player, state.mode);
    else checkBoundary(player, state.mode);
    requireState(player, modes[state.mode][0]);
    state.started = true;
    player.sendData(channel, {stage: state.mode});
}
function verify(player) {
    if (!state.started) throw new Error('missing valid start');
    requireState(player, modes[state.mode][1]);
    if (!state.mode.startsWith('old-')) checkBoundary(player, state.mode);
    console.info('ODD_LEGACY PASS ' + state.mode);
    player.sendData(channel, {stage: 'passed'});
}
NetworkEvents.dataReceived(channel, event => {
    const player = event.player;
    if (!player || String(player.name.string) !== 'OddTester' ||
        player.hasPermissions(2) || player.isCreative() ||
        player.isSpectator()) return;
    let input, stage;
    try {
        input = JSON.parse(String(JsonIO.readString('odd-legacy.json')));
        if (!Array.isArray(input) || !modes[input[0]]) {
            throw new Error('legacy fixture is not enabled');
        }
        stage = String(event.data.getString('stage'));
        if (stage === 'start' && !state.started) start(player, input);
        else if (stage === 'verify') verify(player);
        else throw new Error('unexpected legacy stage');
    } catch (error) {
        console.error('ODD_LEGACY FAILED ' + error);
        player.sendData(channel, {stage: 'failed'});
    }
});
})();
