(() => {
const Minecraft = Java.loadClass('net.minecraft.client.Minecraft');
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

function startCaptures(viewer) {
    if (state.started) return;
    state.started = true;
    state.originalYaw = viewer.getYRot();
    state.originalPitch = viewer.getXRot();
    state.nextCapture = state.ticks;
    global.oddSpawnClient.log('PASS Compact Machines walls at all four edges');
}

function restore(viewer) {
    viewer.setYRot(state.originalYaw);
    viewer.setXRot(state.originalPitch);
}

function finishFrame(viewer, index, reply) {
    if (state.failed || state.index !== index) return;
    global.oddSpawnClient.log('TRACE screenshot callback ' + String(reply));
    state.index++;
    state.capturing = false;
    if (state.index < directions.length) {
        state.nextCapture = state.ticks + 40;
        return;
    }
    restore(viewer);
    global.oddSpawnClient.log('READY one chunk, four player-view frames saved');
}

function captureFrame(viewer) {
    const index = state.index;
    const direction = directions[index];
    state.capturing = true;
    state.frameDeadline = state.ticks + 120;
    viewer.setYRot(direction.yaw);
    viewer.setXRot(0);
    const minecraft = Minecraft.getInstance();
    const filename = `odd-spawn-${direction.name}.png`;
    global.oddSpawnClient.log('TRACE screenshot requested ' + filename);
    Screenshot.grab(minecraft.gameDirectory, filename,
        minecraft.getMainRenderTarget(),
        reply => finishFrame(viewer, index, reply));
}

function visualFailure(viewer, reason) {
    state.failed = true;
    if (state.started) restore(viewer);
    global.oddSpawnClient.log('VISUAL FAIL ' + reason);
}

function waitForWalls(viewer, ticks) {
    const geometry = global.oddSpawnGeometry;
    if (ticks % 80 === 0 || !state.watched) geometry.trace();
    state.watched = true;
    if (ticks >= 440) visualFailure(viewer, 'initial walls not seen by client');
}

function takeNext(viewer, ticks) {
    if (!state.capturing) {
        if (ticks >= state.nextCapture) captureFrame(viewer);
        return;
    }
    if (ticks >= state.frameDeadline) {
        visualFailure(viewer, 'screenshot callback timed out');
    }
}

function advance(viewer, ticks) {
    state.ticks = ticks;
    if (!global.oddSpawnGeometry.inSpawnChunk()) {
        return visualFailure(viewer, 'player outside the actual spawn chunk');
    }
    if (!state.started && global.oddSpawnGeometry.wallCount(0) !== 4) {
        return waitForWalls(viewer, ticks);
    }
    startCaptures(viewer);
    try {
        takeNext(viewer, ticks);
    } catch (error) {
        visualFailure(viewer, String(error));
    }
}

const done = () => state.failed || state.index >= directions.length;
global.oddSpawnViews = {advance: advance, done: done};
})();
