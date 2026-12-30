(() => {
const BlockPos = Java.loadClass('net.minecraft.core.BlockPos');

function position(player, data) {
    const known = data.contains('odd_spawn_boundary_center_x');
    const x = known ? data.getInt('odd_spawn_boundary_center_x') :
        Math.floor(player.getX() / 16);
    const z = known ? data.getInt('odd_spawn_boundary_center_z') :
        Math.floor(player.getZ() / 16);
    return {x: x * 16, y: Math.floor(player.getY()), z: z * 16, known: known};
}

function sample(level, [x, y, z]) {
    const pos = new BlockPos(x, y, z);
    if (!level.hasChunkAt(pos)) return 'unloaded';
    return String(level.getBlock(x, y, z).id);
}

function trace(player) {
    const server = player.server, level = server.overworld();
    const {x, y, z, known} = position(player, server.persistentData);
    const points = [
        [x + 8, y, z + 16], [x - 1, y, z + 8],
        [x + 8, y, z - 1], [x + 16, y, z + 8],
    ];
    const marker = global.oddSpawnProbeEnabled();
    console.info('ODD_SPAWN_PROBE TRACE server origin ' +
        [x, y, z].join(' ') + ', stored=' + known + ', enabled=' + marker);
    console.info('ODD_SPAWN_PROBE TRACE south/west/north/east ' +
        points.map(pos => sample(level, pos)).join(' '));
}

function restartCounts(input) {
    if (!Array.isArray(input)) return null;
    if (input[0] !== 'odd-spawn-probe-restart-v1') return null;
    if (input.length !== 4 || !input.slice(1).every(Number.isInteger)) {
        throw new Error('invalid restart marker');
    }
    return input;
}

function restartMarker() {
    try {
        return restartCounts(JSON.parse(String(
            JsonIO.readString('odd-spawn-probe.json'))));
    } catch (error) {
        console.info('ODD_SPAWN_PROBE TRACE restart marker error ' + error);
        return null;
    }
}

function restartSurvey(player, origin, counts) {
    if (player.server.persistentData.getInt('odd_spawn_boundary_level') !== 5) {
        throw new Error('saved server boundary is not 121 chunks');
    }
    global.oddSpawnLate.perimeter(player, 5);
    const {x, y, z} = origin;
    player.sendData('odd_spawn_probe', {
        stage: 'restart-origin', x: x, y: y, z: z,
        steel: counts[1], bronze: counts[2], aluminium: counts[3],
    });
    console.info('ODD_SPAWN_PROBE PASS saved server boundary level 5');
}

global.oddSpawnProbeSurvey = player => {
    const origin = position(player, player.server.persistentData);
    const {x, y, z, known} = origin;
    if (!known) throw new Error('server spawn boundary origin is not stored');
    const counts = restartMarker();
    if (counts) return restartSurvey(player, origin, counts);
    console.info('ODD_SPAWN_PROBE TRACE sending read-only origin survey');
    player.sendData('odd_spawn_probe', {stage: 'origin', x: x, y: y, z: z});
};

PlayerEvents.loggedIn(event => {
    const player = event.player;
    if (String(player.name.string) !== 'OddTester') return;
    console.info('ODD_SPAWN_PROBE TRACE OddTester login');
    player.server.scheduleInTicks(40, () => {
        try {
            trace(player);
        } catch (error) {
            console.info('ODD_SPAWN_PROBE TRACE diagnostic error ' + error);
        }
    });
});
})();
