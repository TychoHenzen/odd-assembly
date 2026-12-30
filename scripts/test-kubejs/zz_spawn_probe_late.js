// Disposable hosted-only late-tier acceptance. No reward or wall commands.
(() => {
const BlockPos = Java.loadClass('net.minecraft.core.BlockPos');
const Quests = Java.loadClass('dev.ftb.mods.ftbquests.quest.ServerQuestFile');
const TeamData = Java.loadClass('dev.ftb.mods.ftbquests.quest.TeamData');
const preservation = () => global.oddSpawnPreservation;
function read(world, at) {
    const [x, y, z] = at;
    if (!world.hasChunkAt(new BlockPos(x, y, z))) {
        throw new Error('late perimeter chunk unloaded ' + at);
    }
    return String(world.getBlock(x, y, z).id);
}
function wallPoints(data, radius, y) {
    const x = data.getInt('odd_spawn_boundary_center_x') * 16;
    const z = data.getInt('odd_spawn_boundary_center_z') * 16;
    const low = -radius * 16 - 1, high = (radius + 1) * 16;
    const points = [];
    for (let t of [low, 8, high]) {
        points.push([x + low, y, z + t], [x + high, y, z + t],
            [x + t, y, z + low], [x + t, y, z + high]);
    }
    return points;
}
function perimeter(player, radius) {
    const server = player.server, world = server.overworld(), data = server.persistentData;
    if (data.getInt('odd_spawn_boundary_level') !== radius) {
        throw new Error('wrong authoritative boundary radius ' + radius);
    }
    const heights = [world.getMinBuildHeight(), Math.floor(player.getY()),
        world.getMaxBuildHeight() - 1];
    heights.forEach(y => {
        const current = wallPoints(data, radius, y);
        const previous = wallPoints(data, radius - 1, y);
        if (!current.every(at => read(world, at) === 'compactmachines:wall')) {
            throw new Error('missing late wall at radius ' + radius + ' y=' + y);
        }
        if (!previous.every(at => read(world, at) === 'minecraft:air')) {
            throw new Error('former wall remains at radius ' + (radius - 1) + ' y=' + y);
        }
    });
}
function verify(player, state, tier, radius) {
    perimeter(player, radius);
    preservation().verify(player, state.preservation, tier);
    const edge = 2 * radius + 1;
    const count = edge * edge;
    console.info('ODD_SPAWN_PROBE PASS ' + tier + ' perimeter ' + count + ' chunks');
}
function mv(player, state) {
    verify(player, state, 'mv', 3);
    state.phase = 'hv';
    preservation().stageQuest(player, '4C4CB97483A98CC7');
}
function hv(player, state) {
    verify(player, state, 'hv', 4);
    state.phase = 'ev';
    preservation().stageQuest(player, '516C151CB81E4F57');
}
function find(list, predicate, label) {
    const values = list.iterator();
    let value;
    while (values.hasNext()) {
        value = values.next();
        if (predicate(value)) return value;
    }
    throw new Error('native EV reward object missing: ' + label);
}
function evClaims(player) {
    const chapter = find(Quests.INSTANCE.getAllChapters(), c => String(c.getFilename()) === 'ev', 'chapter ev');
    const quest = find(chapter.getQuests(), q => String(q.getCodeString()) === '516C151CB81E4F57', 'quest 516C151CB81E4F57');
    const data = TeamData.get(player), uuid = player.getClass().getMethod('m_20148_', []).invoke(player, []);
    const claimed = id => {
        const reward = find(quest.getRewards(), r => String(r.getCodeString()) === id, 'reward ' + id);
        return String(reward.isTeamReward()) === 'true' &&
            String(data.isRewardClaimed(uuid, reward)) === 'true';
    };
    return {steel: claimed('55A609D45B50B100'), aluminium: claimed('457E605B6105C211')};
}
function first(player, state, order) {
    const claims = evClaims(player);
    if (claims.steel !== (order === 'steel') || claims.aluminium !== (order === 'aluminium')) {
        throw new Error('server EV first reward flags do not match ' + order);
    }
    const radius = order === 'steel' ? 4 : 5;
    perimeter(player, radius);
    state.phase = 'ev-second';
    console.info('ODD_SPAWN_PROBE PASS ev first ' + order + ' verified radius ' + radius);
    player.sendData('odd_spawn_probe', {stage: 'ev-first-verified', first: order});
}
function ev(player, state) {
    const claims = evClaims(player);
    if (!claims.steel || !claims.aluminium) throw new Error('server EV reward still unpaid');
    verify(player, state, 'ev', 5);
    state.phase = 'ev-former';
    state.pad = global.oddSpawnProbePad.seed(player, state.pad, 'former', 5);
}
function permit(player, state) {
    global.oddSpawnProbePad.verifyFormerPlacement(player, state.pad);
    state.phase = 'ev-former-mine';
    player.sendData('odd_spawn_probe', {stage: 'former-mine'});
}
function finish(player, state) {
    global.oddSpawnProbePad.verify(player, state.pad, 'former');
    console.info('ODD_SPAWN_PROBE PASS ev former placement and mining');
    const [x, y, z] = state.preservation.platform;
    player.server.runCommandSilent('execute in minecraft:overworld run tp OddTester ' +
        [x + 0.5, y + 1, z + 0.5].join(' '));
    state.phase = 'done';
    player.sendData('odd_spawn_probe', {stage: 'world-checked'});
}
global.oddSpawnLate = {mv: mv, hv: hv, ev: ev, first: first, permit: permit, finish: finish, perimeter: perimeter};
})();
