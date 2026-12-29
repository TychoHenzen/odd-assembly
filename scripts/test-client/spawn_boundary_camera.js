(() => {
const Float = Java.loadClass('java.lang.Float');

// Forge 47.4.32 runtime IDs for Entity yaw/pitch. On LocalPlayer the
// hosted Rhino did not expose inherited getYRot by its Mojang alias.
function methods(viewer) {
    const cls = viewer.getClass();
    return {
        getYaw: cls.getMethod('m_146908_', []),
        getPitch: cls.getMethod('m_146909_', []),
        setYaw: cls.getMethod('m_146922_', [Float.TYPE]),
        setPitch: cls.getMethod('m_146926_', [Float.TYPE]),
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
}

function restore(camera) {
    rotate(camera, camera.yaw, camera.pitch);
}

global.oddSpawnCamera = {read: read, rotate: rotate, restore: restore};
})();
