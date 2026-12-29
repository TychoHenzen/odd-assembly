// Hosted-only fixture for test-spawn-boundary.ps1. This file is not in the pack.
// Player packets request setup/inspection, never placement, mining or rewards.
const probeChannel = 'odd_spawn_probe';
const probeMarker = 'odd-spawn-probe.json';
const probeState = {phase: 'start', player: null, deadline: 0, pad: null};

function probeEnabled() {
    try {
        const marker = JsonIO.read(probeMarker);
        return marker && String(marker.get('enabled')) === 'true';
    } catch (error) {
        return false;
    }
}

function probeSend(player, stage, point) {
    player.sendData(probeChannel, {stage, ...point});
}

function probeBlock(level, x, y, z) {
    return String(level.getBlock(x, y, z).id);
}

function probeSeed(player, outside) {
    const level = player.server.overworld();
    const data = player.server.persistentData;
    if (!data.contains('odd_spawn_boundary_center_x') || data.getInt('odd_spawn_boundary_level') !== 0) {
        throw new Error('expected the fresh one-chunk spawn boundary');
    }
    const x = data.getInt('odd_spawn_boundary_center_x') * 16 + (outside ? 17 : 15);
    const y = probeState.pad ? probeState.pad.y : Math.floor(player.getY()) + 8;
    const z = data.getInt('odd_spawn_boundary_center_z') * 16 + 7;
    // Leave the actual wall at x=16 untouched. Both fixtures are identical.
    const facing = x + (outside ? 1 : -1);
    const run = text => player.server.runCommandSilent('execute in minecraft:overworld run ' + text);
    run('setblock ' + [facing, y - 1, z].join(' ') + ' minecraft:stone');
    run('setblock ' + [x, y - 1, z].join(' ') + ' minecraft:stone');
    run('setblock ' + [x, y - 1, z + 1].join(' ') + ' minecraft:stone');
    run('setblock ' + [x, y, z].join(' ') + ' minecraft:air');
    run('setblock ' + [x, y, z + 1].join(' ') + ' minecraft:dirt');
    run('item replace entity OddTester hotbar.0 with minecraft:dirt 2');
    run('tp OddTester ' + [facing + 0.5, y, z + 0.5].join(' '));
    if (probeBlock(level, x, y - 1, z) !== 'minecraft:stone' ||
        probeBlock(level, x, y, z) !== 'minecraft:air' ||
        probeBlock(level, x, y, z + 1) !== 'minecraft:dirt') {
        throw new Error('could not seed identical valid survival actions');
    }
    probeState.pad = {x, y, z};
    probeSend(player, outside ? 'outside' : 'inside', probeState.pad);
}

function probeVerify(player, outside) {
    const level = player.server.overworld();
    const {x, y, z} = probeState.pad;
    const placed = probeBlock(level, x, y, z);
    const mined = probeBlock(level, x, y, z + 1);
    const expected = outside ? ['minecraft:air', 'minecraft:dirt'] : ['minecraft:dirt', 'minecraft:air'];
    if (placed !== expected[0] || mined !== expected[1]) {
        throw new Error('authoritative ' + (outside ? 'outside' : 'inside') +
            ' placement/mining states were ' + placed + ' / ' + mined);
    }
    console.info('ODD_SPAWN_PROBE PASS ' + (outside ? 'outside' : 'inside') + ' placement and mining');
}

function probeAdvance(player, stage) {
    if (probeState.phase === 'start' && stage === 'start') {
        probeState.player = String(player.getUUID());
        probeState.deadline = Date.now() + 180000;
        probeState.phase = 'inside';
        return probeSeed(player, false);
    }
    if (probeState.phase === 'inside' && stage === 'inside-done') {
        probeVerify(player, false);
        probeState.phase = 'outside';
        return probeSeed(player, true);
    }
    if (probeState.phase === 'outside' && stage === 'outside-done') {
        probeVerify(player, true);
        probeState.phase = 'steam';
        return player.server.runCommandSilent('ftbquests change_progress OddTester complete 7EBF0F45DD8AC3F1');
    }
    if (probeState.phase === 'steam' && stage === 'steam-done') {
        probeState.phase = 'done';
        return player.server.runCommandSilent('ftbquests change_progress OddTester complete 63AAA4E5929974CF');
    }
    throw new Error('unexpected probe stage: ' + stage);
}

NetworkEvents.dataReceived(probeChannel, event => {
    const player = event.player;
    if (!player || String(player.name.string) !== 'OddTester' || !probeEnabled()) return;
    if (player.hasPermissions(2) || player.isCreative() || player.isSpectator()) return;
    if (probeState.player && probeState.player !== String(player.getUUID())) return;
    try {
        if (probeState.deadline && Date.now() > probeState.deadline) throw new Error('spawn probe timed out');
        probeAdvance(player, String(event.data.getString('stage')));
    } catch (error) {
        probeState.phase = 'failed';
        console.error('ODD_SPAWN_PROBE FAILED ' + error);
        probeSend(player, 'failed', {});
    }
});
