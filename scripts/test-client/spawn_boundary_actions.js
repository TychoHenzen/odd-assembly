(() => {
const Minecraft = Java.loadClass('net.minecraft.client.Minecraft');
const BlockPos = Java.loadClass('net.minecraft.core.BlockPos');
const Hand = Java.loadClass('net.minecraft.world.InteractionHand');
const Vec3 = Java.loadClass('net.minecraft.world.phys.Vec3');
const BlockHit = Java.loadClass('net.minecraft.world.phys.BlockHitResult');
const Direction = Java.loadClass('net.minecraft.core.Direction');
const padActions = {pad: null, since: 0, done: false};
function receive(stage, data) {
    if (stage === 'former-mine') {
        if (!padActions.placed) throw new Error('no former placement sent');
        padActions.mining = true;
        padActions.since = global.oddSpawnClient.ticks();
        return;
    }
    const x = data.getInt('x'), y = data.getInt('y'), z = data.getInt('z');
    padActions.pad = {
        stage: stage, x: x, y: y, z: z,
        standX: data.getInt('standX'), standZ: data.getInt('standZ'),
    };
    padActions.since = global.oddSpawnClient.ticks();
    if (stage === 'former') {
        padActions.placed = 0;
        padActions.reported = false;
        padActions.mining = false;
        global.oddSpawnFormer.closeBook();
    }
}

function place(mode, player, pad) {
    const {x, y, z} = pad;
    const support = new BlockPos(x, y - 1, z);
    const top = new Vec3(x + 0.5, y, z + 0.5);
    const hit = new BlockHit(top, Direction.UP, support, false);
    return mode.useItemOn(player, Hand.MAIN_HAND, hit);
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

function awaitPlacement(player, age) {
    if (age >= 160) throw new Error('server never confirmed placement');
    if (padActions.reported || age < padActions.placed + 3) return;
    padActions.reported = true;
    global.oddSpawnClient.send(player, 'former-placed');
}

function formerPlace(player, pad, age) {
    if (age < 20) return;
    if (padActions.placed) return awaitPlacement(player, age);
    const former = global.oddSpawnFormer, sample = former.measure(player, pad);
    if (!former.ready(sample)) {
        if (age >= 80) {
            throw new Error('former setup mismatch: ' + former.trace(sample));
        }
        return;
    }
    former.trace(sample);
    const result = place(survivalMode(), player, pad);
    global.oddSpawnClient.log('TRACE former native use result ' + result);
    padActions.placed = age;
}

function waitingForFormer(pad) {
    return pad.stage === 'former' && !padActions.mining;
}

function firstPlaceDue(pad, age) {
    return age === 20 && pad.stage !== 'former';
}

function advance(player, ticks) {
    const pad = padActions.pad;
    if (!pad) return;
    const age = ticks - padActions.since;
    if (waitingForFormer(pad)) return formerPlace(player, pad, age);
    const mode = survivalMode();
    if (age === 75) return finish(mode, player, pad);
    if (firstPlaceDue(pad, age)) return place(mode, player, pad);
    mine(mode, pad, age);
}

global.oddSpawnActions = {
    receive: receive, advance: advance, done: () => padActions.done,
    pending: () => padActions.pad !== null,
};
})();
