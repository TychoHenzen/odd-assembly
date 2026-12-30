(() => {
const Minecraft = Java.loadClass('net.minecraft.client.Minecraft');
const Screenshot = Java.loadClass('net.minecraft.client.Screenshot');
const directions = [
    {name: 'south', yaw: 0}, {name: 'west', yaw: 90},
    {name: 'north', yaw: 180}, {name: 'east', yaw: -90},
];
const state = {index: 0, ticks: 0, next: 0};
function log(message) {
    global.oddSpawnClient.log(message);
}

function startCaptures(viewer) {
    if (state.camera) return;
    state.camera = global.oddSpawnCamera.read(viewer);
    state.next = state.ticks;
    log('PASS Compact Machines walls at all four edges');
}

function finishFrame(index, reply) {
    if (state.failed || state.index !== index) return;
    log('TRACE screenshot callback ' + String(reply));
    state.index++;
    state.capturing = false;
    state.oriented = false;
    state.next = state.ticks + 40;
}
function rotateTo(index) {
    const yaw = directions[index].yaw;
    state.gate = global.oddSpawnCamera.begin(state.camera, yaw, state.ticks);
    state.oriented = true;
    state.next = state.ticks + 3;
}

function captureFrame(index, minecraft, observed) {
    state.capturing = true;
    state.frameDeadline = state.ticks + 120;
    const filename = 'odd-spawn-' + directions[index].name + '.png';
    const yaw = global.oddSpawnCamera.normalize(directions[index].yaw);
    log('FRAME ' + filename + ' expected=' + yaw + ',0 rendered=' +
        observed.yaw + ',' + observed.pitch + ' stable=' + state.gate.stable);
    Screenshot.grab(minecraft.gameDirectory, filename,
        minecraft.getMainRenderTarget(), reply => finishFrame(index, reply));
}
function finishVisuals() {
    global.oddSpawnCamera.restore(state.camera);
    state.saved = true;
    log('READY one chunk, four player-view frames saved');
}

function visualFailure(reason) {
    state.failed = true;
    log('VISUAL FAIL ' + reason);
    if (!state.camera) return;
    try {
        global.oddSpawnCamera.restore(state.camera);
    } catch (error) {
        log('TRACE could not restore camera: ' + error);
    }
}
function waitForWalls(ticks) {
    if (ticks % 80 === 0 || !state.watched) global.oddSpawnGeometry.trace();
    state.watched = true;
    if (ticks >= 440) visualFailure('initial walls not seen by client');
}
function waitForCallback(ticks) {
    if (ticks >= state.frameDeadline) visualFailure('callback timed out');
}
function takeNext(ticks) {
    if (state.index === directions.length) return finishVisuals();
    if (state.capturing) return waitForCallback(ticks);
    if (ticks < state.next) return;
    if (!state.oriented) return rotateTo(state.index);
    captureOrWait(ticks);
}
function captureOrWait(ticks) {
    const minecraft = Minecraft.getInstance();
    const observed = global.oddSpawnCamera.poll(state.gate, minecraft, ticks);
    if (observed) captureFrame(state.index, minecraft, observed);
}

function advance(viewer, ticks) {
    state.ticks = ticks;
    try {
        if (!global.oddSpawnGeometry.inSpawnChunk()) {
            return visualFailure('player outside the actual spawn chunk');
        }
        if (!state.camera && global.oddSpawnGeometry.wallCount(0) !== 4) {
            return waitForWalls(ticks);
        }
        startCaptures(viewer);
        takeNext(ticks);
    } catch (error) {
        visualFailure(String(error));
    }
}
const done = () => state.failed || state.saved;
global.oddSpawnViews = {advance: advance, done: done};
})();
