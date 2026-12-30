(() => {
const Minecraft = Java.loadClass('net.minecraft.client.Minecraft');
const Screenshot = Java.loadClass('net.minecraft.client.Screenshot');
const File = Java.loadClass('java.io.File');
const ImageIO = Java.loadClass('javax.imageio.ImageIO');
const directions = [
    {name: 'south', yaw: 0}, {name: 'west', yaw: 90},
    {name: 'north', yaw: 180}, {name: 'east', yaw: -90},
];
const state = {index: 0, ticks: 0, next: 0};
const wallPixelRatio = 0.65;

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
    if (!frameShowsWall(index)) return;
    state.index++;
    state.capturing = false;
    state.oriented = false;
    state.next = state.ticks + 40;
}

function frameShowsWall(index) {
    const minecraft = Minecraft.getInstance();
    const filename = 'odd-spawn-' + directions[index].name + '.png';
    const frame = ImageIO.read(new File(minecraft.gameDirectory,
        'screenshots/' + filename));
    if (!frame) {
        visualFailure(filename + ' could not be decoded');
        return false;
    }

    const centerX = Math.floor(frame.getWidth() / 2);
    const centerY = Math.floor(frame.getHeight() / 2);
    const halfWidth = Math.floor(frame.getWidth() * 0.1);
    const halfHeight = Math.floor(frame.getHeight() * 0.1);
    let wallPixels = 0;
    let sampledPixels = 0;
    for (let y = centerY - halfHeight; y < centerY + halfHeight; y += 2) {
        for (let x = centerX - halfWidth; x < centerX + halfWidth; x += 2) {
            const color = frame.getRGB(x, y);
            const red = (color >> 16) & 255;
            const green = (color >> 8) & 255;
            const blue = color & 255;
            if (red >= 20 && red <= 65 &&
                green >= 20 && green <= 65 &&
                blue >= 20 && blue <= 65 &&
                Math.max(red, green, blue) - Math.min(red, green, blue) < 12) {
                wallPixels++;
            }
            sampledPixels++;
        }
    }

    const ratio = wallPixels / sampledPixels;
    log('TRACE ' + directions[index].name + ' center wall pixels ' +
        wallPixels + '/' + sampledPixels);
    if (ratio < wallPixelRatio) {
        visualFailure(filename + ' center view is not visibly framed by the wall');
        return false;
    }
    return true;
}

function rotateTo(index) {
    global.oddSpawnCamera.rotate(state.camera, directions[index].yaw, 0);
    state.oriented = true;
    // At least one render must observe the new camera angle before the grab.
    state.next = state.ticks + 2;
}

function captureFrame(index) {
    state.capturing = true;
    state.frameDeadline = state.ticks + 120;
    const minecraft = Minecraft.getInstance();
    const filename = 'odd-spawn-' + directions[index].name + '.png';
    log('TRACE screenshot requested ' + filename);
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
    captureFrame(state.index);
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
