(() => {
const Minecraft = Java.loadClass('net.minecraft.client.Minecraft');
const BlockPos = Java.loadClass('net.minecraft.core.BlockPos');
const Screenshot = Java.loadClass('net.minecraft.client.Screenshot');
const Registries = Java.loadClass(
    'net.minecraft.core.registries.BuiltInRegistries');
const directions = [
    {name: 'south', yaw: 0},
    {name: 'west', yaw: 90},
    {name: 'north', yaw: 180},
    {name: 'east', yaw: -90},
];
const state = {
    ticks: 0, index: 0, started: false, capturing: false, failed: false,
};

function samplePositions(radius) {
    const {x, y, z} = state.spawn;
    const low = -radius * 16 - 1;
    const high = (radius + 1) * 16;
    return [
        new BlockPos(x + 8, y, z + high),
        new BlockPos(x + low, y, z + 8),
        new BlockPos(x + 8, y, z + low),
        new BlockPos(x + high, y, z + 8),
    ];
}

function wallCount(radius) {
    return samplePositions(radius).filter(pos => {
        const block = Client.level.getBlockState(pos).getBlock();
        const id = String(Registries.BLOCK.getKey(block));
        return id === 'compactmachines:wall';
    }).length;
}

function startCaptures(viewer) {
    state.started = true;
    state.originalYaw = viewer.getYRot();
    state.originalPitch = viewer.getXRot();
    state.nextCapture = state.ticks;
    global.oddSpawnClient.log('PASS Compact Machines walls at all four edges');
}

function finishFrame(viewer) {
    state.index++;
    state.capturing = false;
    if (state.index < directions.length) {
        state.nextCapture = state.ticks + 40;
        return;
    }
    viewer.setYRot(state.originalYaw);
    viewer.setXRot(state.originalPitch);
    global.oddSpawnClient.log('READY one chunk, four player-view frames saved');
}

function captureFrame(viewer) {
    const direction = directions[state.index];
    state.capturing = true;
    viewer.setYRot(direction.yaw);
    viewer.setXRot(0);
    const minecraft = Minecraft.getInstance();
    const filename = `odd-spawn-${direction.name}.png`;
    Screenshot.grab(minecraft.gameDirectory, filename,
        minecraft.getMainRenderTarget(), () => finishFrame(viewer));
}

function spawnOf(viewer) {
    return {
        x: Math.floor(viewer.getX() / 16) * 16,
        y: Math.floor(viewer.getY()),
        z: Math.floor(viewer.getZ() / 16) * 16,
    };
}

function observe(viewer, ticks) {
    state.ticks = ticks;
    state.spawn = state.spawn || spawnOf(viewer);
}

function advance(viewer, ticks) {
    observe(viewer, ticks);
    if (wallCount(0) !== 4) return;
    if (!state.started) startCaptures(viewer);
    if (state.capturing || ticks < state.nextCapture) return;
    captureFrame(viewer);
}

const done = () => state.index >= directions.length;
global.oddSpawnViews = {wallCount: wallCount, advance: advance, done: done};
})();
