(() => {
const Minecraft = Java.loadClass('net.minecraft.client.Minecraft');
const BlockPos = Java.loadClass('net.minecraft.core.BlockPos');
const Hand = Java.loadClass('net.minecraft.world.InteractionHand');
const Vec3 = Java.loadClass('net.minecraft.world.phys.Vec3');
const BlockHit = Java.loadClass('net.minecraft.world.phys.BlockHitResult');
const Direction = Java.loadClass('net.minecraft.core.Direction');
const padActions = {pad: null, since: 0, done: false};

function receive(stage, data) {
    const x = data.getInt('x'), y = data.getInt('y'), z = data.getInt('z');
    padActions.pad = {stage: stage, x: x, y: y, z: z};
    padActions.since = global.oddSpawnClient.ticks();
}

function place(mode, player, pad) {
    const {x, y, z} = pad;
    const support = new BlockPos(x, y - 1, z);
    const top = new Vec3(x + 0.5, y, z + 0.5);
    const hit = new BlockHit(top, Direction.UP, support, false);
    mode.useItemOn(player, Hand.MAIN_HAND, hit);
}

function finish(mode, player, pad) {
    mode.stopDestroyBlock();
    padActions.pad = null;
    global.oddSpawnClient.send(player, pad.stage + '-done');
    padActions.done = pad.stage !== 'inside';
}

function mine(mode, pad, age) {
    const target = new BlockPos(pad.x, pad.y, pad.z + 1);
    if (age === 25) return mode.startDestroyBlock(target, Direction.UP);
    if (age > 25) mode.continueDestroyBlock(target, Direction.UP);
}

function survivalMode() {
    const mode = Minecraft.getInstance().gameMode;
    if (String(mode.getPlayerMode().getName()) !== 'survival') {
        throw new Error('test player is not in survival');
    }
    return mode;
}

function advance(player, ticks) {
    const pad = padActions.pad;
    if (!pad) return;
    const age = ticks - padActions.since;
    const mode = survivalMode();
    if (age === 75) return finish(mode, player, pad);
    if (age === 20) return place(mode, player, pad);
    mine(mode, pad, age);
}

global.oddSpawnActions = {
    receive: receive, advance: advance, done: () => padActions.done,
    pending: () => padActions.pad !== null,
};
})();
