(() => {
const BlockPos = Java.loadClass('net.minecraft.core.BlockPos');
const Integer = Java.loadClass('java.lang.Integer');
const wall = 'compactmachines:wall';

function edges({x, z}, radius) {
    const left = (x - radius) * 16 - 1, right = (x + radius + 1) * 16;
    const near = (z - radius) * 16 - 1, far = (z + radius + 1) * 16;
    return [
        [left, near, left, far], [right, near, right, far],
        [left + 1, near, right - 1, near], [left + 1, far, right - 1, far],
    ];
}

function loadEdges(world, lines) {
    const getChunk = world.getClass().getMethod('m_6325_',
        [Integer.TYPE, Integer.TYPE]);
    function acquire(x, z) {
        const pos = new BlockPos(x * 16, 0, z * 16);
        if (world.hasChunkAt(pos)) return;
        // Level#getChunk(int,int) requests a FULL chunk synchronously.
        getChunk.invoke(world, [
            Integer.valueOf(String(x)), Integer.valueOf(String(z)),
        ]);
        if (!world.hasChunkAt(pos)) throw new Error('wall chunk not loaded');
    }
    function edgeChunks([x1, z1, x2, z2]) {
        for (let x = Math.floor(x1 / 16); x <= Math.floor(x2 / 16); x++) {
            for (let z = Math.floor(z1 / 16); z <= Math.floor(z2 / 16); z++) {
                acquire(x, z);
            }
        }
    }
    lines.forEach(edgeChunks);
}

// Vanilla fill allows at most 32768 blocks; wider late-tier walls need
// shorter vertical slices. Earlier radii retain their existing 200 blocks.
function sliceHeight([x1, z1, x2, z2]) {
    const length = (x2 - x1 + 1) * (z2 - z1 + 1);
    return Math.min(200, Math.floor(32768 / length));
}

function draw(server, plan, block) {
    const {lines, bottom, top} = plan;
    const replace = block === 'air' ? wall : 'air';
    function fillSlice([x1, z1, x2, z2], y, height) {
        const end = Math.min(top, y + height - 1);
        const bounds = [x1, y, z1, x2, end, z2].join(' ');
        const cmd = 'fill ' + bounds + ' ' + block + ' replace ' + replace;
        // check_pack: ignore (dimension)
        server.runCommandSilent('execute in minecraft:overworld run ' + cmd);
        // check_pack: end
    }
    lines.forEach(edge => {
        const height = sliceHeight(edge);
        for (let y = bottom; y <= top; y += height) fillSlice(edge, y, height);
    });
}

function prepare(server, center, radius) {
    const world = server.overworld(), lines = edges(center, radius);
    loadEdges(world, lines);
    const plan = {
        lines: lines,
        bottom: world.getMinBuildHeight(),
        top: world.getMaxBuildHeight() - 1,
    };
    return block => draw(server, plan, block);
}

global.oddSpawnWalls = {prepare: prepare};
})();
