(() => {
const BlockPos = Java.loadClass('net.minecraft.core.BlockPos');
const boilerId = 'gtceu:lp_steam_solid_boiler';

function read(player, at) {
    const world = player.server.overworld();
    const [x, y, z] = at;
    if (!world.hasChunkAt(new BlockPos(x, y, z))) {
        throw new Error('preservation sample chunk is unloaded: ' + at);
    }
    return String(world.getBlock(x, y, z).id);
}

function isAir(id) {
    return ['minecraft:air', 'minecraft:cave_air', 'minecraft:void_air']
        .includes(id);
}

function placeBoiler(player, at) {
    if (!isAir(read(player, at))) throw new Error('boiler fixture is occupied');
    const cmd = 'setblock ' + at.join(' ') + ' ' + boilerId;
    player.server.runCommandSilent('execute in minecraft:overworld run ' + cmd);
    if (read(player, at) !== boilerId) throw new Error('boiler did not place');
}

function requireVoid(player, columns) {
    if (!columns.every(at => isAir(read(player, at)))) {
        throw new Error('newly accessible space is not void at tested samples');
    }
}

function snapshot(player) {
    const x = Math.floor(player.getX()), y = Math.floor(player.getY());
    const z = Math.floor(player.getZ());
    const data = player.server.persistentData;
    const edgeX = data.getInt('odd_spawn_boundary_center_x') * 16;
    const edgeZ = data.getInt('odd_spawn_boundary_center_z') * 16;
    const platform = [x, y - 1, z];
    const platformId = read(player, platform);
    if (isAir(platformId)) throw new Error('no original platform under spawn');
    const boiler = [x, y + 6, z];
    const voids = [
        [edgeX + 40, y - 1, edgeZ + 8], [edgeX + 40, y - 24, edgeZ + 8],
        [edgeX + 8, y - 1, edgeZ + 40], [edgeX + 8, y - 24, edgeZ + 40],
    ];
    requireVoid(player, voids);
    placeBoiler(player, boiler);
    return {platform: platform, id: platformId, boiler: boiler, voids: voids};
}

function verify(player, baseline, tier) {
    if (read(player, baseline.platform) !== baseline.id) {
        throw new Error(tier + ' changed the original platform sample');
    }
    if (read(player, baseline.boiler) !== boilerId) {
        throw new Error(tier + ' changed the unpowered boiler fixture');
    }
    requireVoid(player, baseline.voids);
    console.info('ODD_SPAWN_PROBE PASS ' + tier + ' platform, boiler and void');
}

function stageQuest(player, id) {
    // Change completion, never grant rewards or expand the footprint.
    const command = 'ftbquests change_progress OddTester complete ' + id;
    player.server.runCommandSilent(command);
}

function checkSteam(player, probeState) {
    const saved = probeState.preservation;
    verify(player, saved, 'steam');
    probeState.phase = 'former';
    probeState.pad = global.oddSpawnProbePad.seed(player, probeState.pad,
        'former');
}

function permitFormerMining(player, probeState) {
    global.oddSpawnProbePad.verifyFormerPlacement(player, probeState.pad);
    probeState.phase = 'former-mine';
    player.sendData('odd_spawn_probe', {stage: 'former-mine'});
}

function stageLv(player, probeState) {
    global.oddSpawnProbePad.verify(player, probeState.pad, 'former');
    probeState.phase = 'lv';
    stageQuest(player, '63AAA4E5929974CF');
}

function checkLv(player, probeState) {
    verify(player, probeState.preservation, 'lv');
    probeState.phase = 'done';
    player.sendData(probeChannel, {stage: 'world-checked'});
}

global.oddSpawnPreservation = {
    snapshot: snapshot, stageQuest: stageQuest,
    steam: checkSteam, lv: stageLv, checkLv: checkLv,
    permit: permitFormerMining,
};
})();
