// Test-only client capture for the spawn wall check in test-spawn-boundary.ps1.

const Minecraft = Java.loadClass('net.minecraft.client.Minecraft');
const BlockPos = Java.loadClass('net.minecraft.core.BlockPos');
const BuiltInRegistries = Java.loadClass('net.minecraft.core.registries.BuiltInRegistries');
const Screenshot = Java.loadClass('net.minecraft.client.Screenshot');
const directions = [
    {name: 'south', yaw: 0},
    {name: 'west', yaw: 90},
    {name: 'north', yaw: 180},
    {name: 'east', yaw: -90},
];
const state = {ticks: 0, index: 0, started: false, capturing: false, failed: false};

function log(message) {
    console.info('ODD_SPAWN_BOUNDARY ' + message);
}

function tick() {
    if (state.failed || !Client.player || !Client.level) return;
    state.ticks++;
    if (state.ticks < 200) return;

    try {
        const player = Client.player;
        const chunkX = Math.floor(player.getX() / 16);
        const chunkZ = Math.floor(player.getZ() / 16);
        const y = Math.floor(player.getY());
        const samples = [
            new BlockPos(chunkX * 16 + 8, y, (chunkZ + 1) * 16),
            new BlockPos(chunkX * 16 - 1, y, chunkZ * 16 + 8),
            new BlockPos(chunkX * 16 + 8, y, chunkZ * 16 - 1),
            new BlockPos((chunkX + 1) * 16, y, chunkZ * 16 + 8),
        ];
        for (let index = 0; index < samples.length; index++) {
            const block = String(BuiltInRegistries.BLOCK.getKey(
                Client.level.getBlockState(samples[index]).getBlock()));
            if (!block.includes('compactmachines:wall')) {
                state.failed = true;
                log(`FAILED ${directions[index].name} edge is ${block}`);
                return;
            }
        }

        if (!state.started) {
            state.started = true;
            state.originalYaw = player.getYRot();
            state.originalPitch = player.getXRot();
            state.nextCapture = state.ticks;
            log('PASS all four spawn chunk edges contain Compact Machines walls');
        }
        if (state.capturing || state.ticks < state.nextCapture) return;

        const direction = directions[state.index];
        state.capturing = true;
        player.setYRot(direction.yaw);
        player.setXRot(0);
        const minecraft = Minecraft.getInstance();
        Screenshot.grab(minecraft.gameDirectory, `odd-spawn-${direction.name}.png`,
            minecraft.getMainRenderTarget(), () => {
                state.index++;
                state.capturing = false;
                if (state.index === directions.length) {
                    player.setYRot(state.originalYaw);
                    player.setXRot(state.originalPitch);
                    log('DONE four player-view frames saved');
                } else {
                    state.nextCapture = state.ticks + 40;
                }
            });
    } catch (error) {
        state.failed = true;
        log(`FAILED ${error}`);
    }
}

ClientEvents.tick(tick);
