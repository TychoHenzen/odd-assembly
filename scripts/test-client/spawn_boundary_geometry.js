(() => {
const BlockPos = Java.loadClass('net.minecraft.core.BlockPos');
const Registries = Java.loadClass(
    'net.minecraft.core.registries.BuiltInRegistries');
let origin, surveyed = false, inSpawnChunk = false;

function captureOrigin(player, level) {
    origin = {
        x: Math.floor(player.getX() / 16) * 16,
        y: Math.floor(player.getY()),
        z: Math.floor(player.getZ() / 16) * 16,
        level: level,
    };
    global.oddSpawnClient.log('TRACE origin ' +
        [origin.x, origin.y, origin.z].join(' '));
}

function useServerOrigin(data) {
    const x = data.getInt('x'), y = data.getInt('y'), z = data.getInt('z');
    inSpawnChunk = x === origin.x && z === origin.z;
    origin.x = x;
    origin.y = y;
    origin.z = z;
    surveyed = true;
    global.oddSpawnClient.log('TRACE authoritative origin ' +
        [x, y, z].join(' ') + ', player in spawn chunk=' + inSpawnChunk);
}

function positions(radius) {
    const {x, y, z} = origin;
    const low = -radius * 16 - 1, high = (radius + 1) * 16;
    return [
        new BlockPos(x + 8, y, z + high), new BlockPos(x + low, y, z + 8),
        new BlockPos(x + 8, y, z + low), new BlockPos(x + high, y, z + 8),
    ];
}

function sample(pos) {
    const level = origin.level;
    if (!level.hasChunkAt(pos)) return 'unloaded';
    const block = level.getBlockState(pos).getBlock();
    return String(Registries.BLOCK.getKey(block));
}

function wallCount(radius) {
    const ids = positions(radius).map(sample);
    if (ids.includes('unloaded')) return -1;
    return ids.filter(id => id === 'compactmachines:wall').length;
}

function trace() {
    global.oddSpawnClient.log('TRACE south/west/north/east ' +
        positions(0).map(sample).join(' '));
}

global.oddSpawnGeometry = {
    captureOrigin: captureOrigin, wallCount: wallCount, trace: trace,
    useServerOrigin: useServerOrigin, surveyed: () => surveyed,
    inSpawnChunk: () => inSpawnChunk,
};
})();
