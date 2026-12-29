// Test-only capture for test-spawn-boundary.ps1.
const Minecraft = Java.loadClass('net.minecraft.client.Minecraft');
const BlockPos = Java.loadClass('net.minecraft.core.BlockPos');
const BuiltInRegistries = Java.loadClass(
    'net.minecraft.core.registries.BuiltInRegistries');
const Screenshot = Java.loadClass('net.minecraft.client.Screenshot');
const directions = [
    {name: 'south', yaw: 0},
    {name: 'west', yaw: 90},
    {name: 'north', yaw: 180},
    {name: 'east', yaw: -90},
];
const state = {
    ticks: 0, index: 0, started: false, capturing: false, failed: false,
};

function log(message) {
    console.info('ODD_SPAWN_BOUNDARY ' + message);
}

function samplePositions(viewer) {
    const x = Math.floor(viewer.getX() / 16) * 16;
    const z = Math.floor(viewer.getZ() / 16) * 16;
    const y = Math.floor(viewer.getY());
    return [
        new BlockPos(x + 8, y, z + 16),
        new BlockPos(x - 1, y, z + 8),
        new BlockPos(x + 8, y, z - 1),
        new BlockPos(x + 16, y, z + 8),
    ];
}

function checkWalls(viewer) {
    const samples = samplePositions(viewer);
    for (let i = 0; i < samples.length; i++) {
        const sample = Client.level.getBlockState(samples[i]).getBlock();
        const block = String(BuiltInRegistries.BLOCK.getKey(sample));
        if (block.includes('compactmachines:wall')) continue;
        state.failed = true;
        log(`FAILED ${directions[i].name} edge is ${block}`);
        return false;
    }
    return true;
}

function startCaptures(viewer) {
    state.started = true;
    state.originalYaw = viewer.getYRot();
    state.originalPitch = viewer.getXRot();
    state.nextCapture = state.ticks;
    log('PASS all four spawn chunk edges contain Compact Machines walls');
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
    log('DONE four player-view frames saved');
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

function waitForCapture() {
    if (state.failed || state.index >= directions.length) return true;
    if (!Client.player || !Client.level) return true;
    return ++state.ticks < 200;
}

function advanceCaptures(boundaryViewer) {
    if (!checkWalls(boundaryViewer)) return;
    if (!state.started) startCaptures(boundaryViewer);
    if (state.capturing || state.ticks < state.nextCapture) return;
    captureFrame(boundaryViewer);
}

function tick() {
    if (waitForCapture()) return;
    try {
        advanceCaptures(Client.player);
    } catch (error) {
        state.failed = true;
        log(`FAILED ${error}`);
    }
}

ClientEvents.tick(tick);
