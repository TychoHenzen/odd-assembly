(() => {
const channel = 'odd_spawn_probe';

function block(player, [x, y, z]) {
    const level = player.server.overworld();
    return String(level.getBlock(x, y, z).id);
}
const offsets = {inside: 15, outside: 17, former: 16};
function coordinates(player, previous, stage, radius) {
    const data = player.server.persistentData;
    const level = stage === 'former' ? radius : 0;
    if (!data.contains('odd_spawn_boundary_center_x') ||
        data.getInt('odd_spawn_boundary_level') !== level) {
        throw new Error('unexpected spawn boundary level for ' + stage);
    }
    return {
        x: data.getInt('odd_spawn_boundary_center_x') * 16 +
            (stage === 'former' ? radius * 16 : offsets[stage]),
        y: previous ? previous.y : Math.floor(player.getY()) + 8,
        z: data.getInt('odd_spawn_boundary_center_z') * 16 + 7,
    };
}

function standFor({x, z}, stage) {
    // Inside's dirt remains at x=15,z=7; stand north of both former targets.
    if (stage === 'former') return [x, z - 1];
    return [x + (stage === 'outside' ? 1 : -1), z];
}
function requireOpenLine(player, {x, y, z, standX, standZ}) {
    const points = [
        [x, y, z], [x, y, z + 1], [x, y - 1, z], [x, y - 1, z + 1],
        [standX, y - 1, standZ], [standX, y, standZ],
        [standX, y + 1, standZ],
    ];
    if (!points.every(at => block(player, at) === 'minecraft:air')) {
        throw new Error('former wall line was not already clear after Steam');
    }
}

function prepare(player, pad, stage) {
    const {x, y, z, standX, standZ} = pad;
    const run = text => player.server.runCommandSilent(
        'execute in minecraft:overworld run ' + text);
    const set = (pos, id) => run('setblock ' + pos.join(' ') + ' ' + id);
    set([standX, y - 1, standZ], 'minecraft:stone');
    set([x, y - 1, z], 'minecraft:stone');
    set([x, y - 1, z + 1], 'minecraft:stone');
    if (stage !== 'former') set([x, y, z], 'minecraft:air');
    set([x, y, z + 1], 'minecraft:dirt');
    const slot = stage === 'former' ? 'weapon.mainhand' : 'hotbar.0';
    run('item replace entity OddTester ' + slot + ' with minecraft:dirt 2');
    run('tp OddTester ' + [standX + 0.5, y, standZ + 0.5].join(' '));
}

function actions(player, {x, y, z}) {
    return [block(player, [x, y, z]), block(player, [x, y, z + 1])].join('/');
}
function seed(player, previous, stage, radius) {
    const pad = coordinates(player, previous, stage, radius || 1);
    const [standX, standZ] = standFor(pad, stage);
    pad.standX = standX;
    pad.standZ = standZ;
    // Never clear the former boundary in the fixture itself.
    if (stage === 'former') requireOpenLine(player, pad);
    prepare(player, pad, stage);
    if (block(player, [pad.x, pad.y - 1, pad.z]) !== 'minecraft:stone' ||
        actions(player, pad) !== 'minecraft:air/minecraft:dirt') {
        throw new Error('could not seed identical valid survival actions');
    }
    const {x, y, z} = pad;
    player.sendData(channel, {
        stage: stage, x: x, y: y, z: z, standX: standX, standZ: standZ,
    });
    return pad;
}
function verifyFormerPlacement(player, pad) {
    const observed = actions(player, pad);
    if (observed !== 'minecraft:dirt/minecraft:dirt') {
        const pose = [player.getX(), player.getY(), player.getZ()].join(' ');
        const debug = pose + ' hand ' + player.mainHandItem.id;
        console.info('ODD_SPAWN_PROBE TRACE former pose ' + debug);
        throw new Error('former placement before mining: ' + observed);
    }
    console.info('ODD_SPAWN_PROBE TRACE server saw former dirt before mining');
}

function verify(player, pad, stage) {
    const want = stage === 'outside'
        ? 'minecraft:air/minecraft:dirt' : 'minecraft:dirt/minecraft:air';
    const observed = actions(player, pad);
    if (observed !== want) {
        throw new Error('authoritative ' + stage + ' states were ' + observed);
    }
    console.info('ODD_SPAWN_PROBE PASS ' + stage + ' placement and mining');
}

global.oddSpawnProbePad = {
    seed: seed, verify: verify, verifyFormerPlacement: verifyFormerPlacement,
};
})();
