(() => {
const Float = Java.loadClass('java.lang.Float');
const RenderSystem = Java.loadClass('com.mojang.blaze3d.systems.RenderSystem');

// Forge 47.4.32 runtime IDs for Entity yaw/pitch. On LocalPlayer the
// hosted Rhino did not expose inherited getYRot by its Mojang alias.
function methods(viewer) {
    const cls = viewer.getClass();
    return {
        getYaw: cls.getMethod('m_146908_', []),
        getPitch: cls.getMethod('m_146909_', []),
        setYaw: cls.getMethod('m_146922_', [Float.TYPE]),
        setPitch: cls.getMethod('m_146926_', [Float.TYPE]),
        oldYaw: cls.getField('f_19859_'),
        oldPitch: cls.getField('f_19860_'),
    };
}

function read(viewer) {
    const found = methods(viewer);
    return {
        viewer: viewer, found: found,
        yaw: Number(found.getYaw.invoke(viewer, [])),
        pitch: Number(found.getPitch.invoke(viewer, [])),
    };
}

function rotate(camera, yaw, pitch) {
    camera.found.setYaw.invoke(camera.viewer, [Float.valueOf(String(yaw))]);
    camera.found.setPitch.invoke(camera.viewer, [Float.valueOf(String(pitch))]);
    // Camera.setup interpolates these previous-tick Entity rotations.
    camera.found.oldYaw.setFloat(camera.viewer, yaw);
    camera.found.oldPitch.setFloat(camera.viewer, pitch);
}

function restore(camera) {
    rotate(camera, camera.yaw, camera.pitch);
}

// Actual GameRenderer main Camera, updated by Camera.setup during world render.
function rendered(minecraft) {
    const field = minecraft.getClass().getField('f_91063_');
    const renderer = field.get(minecraft);
    const main = renderer.getClass().getMethod('m_109153_', []);
    const camera = main.invoke(renderer, []);
    const cls = camera.getClass();
    const get = name => cls.getMethod(name, []).invoke(camera, []);
    return {
        yaw: normalize(Number(get('m_90590_'))),
        pitch: normalize(Number(get('m_90589_'))),
        ready: String(get('m_90593_')) === 'true',
        attached: String(get('m_90594_')) === 'true',
        viewer: get('m_90592_'),
    };
}

function normalize(angle) {
    return ((angle + 180) % 360 + 360) % 360 - 180;
}

function agrees(sample, viewer, yaw) {
    return sample.ready && !sample.attached && sample.viewer.equals(viewer) &&
        Math.abs(normalize(sample.yaw - yaw)) <= 0.5 &&
        Math.abs(sample.pitch) <= 0.5;
}

// Read the actual camera of the last world render before grabbing its target.
function begin(camera, yaw, ticks) {
    rotate(camera, yaw, 0);
    return {camera: camera, yaw: yaw, deadline: ticks + 120, stable: 0};
}

function poll(gate, minecraft, ticks) {
    const sample = rendered(minecraft);
    if (!agrees(sample, gate.camera.viewer, gate.yaw)) {
        gate.stable = 0;
        if (ticks >= gate.deadline) {
            throw new Error('camera mismatch ' + gate.yaw + ': ' +
                sample.yaw + ',' + sample.pitch);
        }
        rotate(gate.camera, gate.yaw, 0);
        return null;
    }
    if (++gate.stable < 3) return null;
    if (String(RenderSystem.isOnRenderThread()) !== 'true') {
        throw new Error('capture not on render thread');
    }
    return sample;
}

global.oddSpawnCamera = {
    read: read, rotate: rotate, restore: restore, rendered: rendered,
    normalize: normalize, agrees: agrees, begin: begin, poll: poll,
};
})();
