(() => {
const Minecraft = Java.loadClass('net.minecraft.client.Minecraft');
const BlockPos = Java.loadClass('net.minecraft.core.BlockPos');
const Registries = Java.loadClass(
    'net.minecraft.core.registries.BuiltInRegistries');

function closeBook() {
    // The Steam reward opens FTB Quests. Return to ordinary gameplay controls.
    Minecraft.getInstance().currentScreen = null;
}

function blockId(level, [x, y, z]) {
    const pos = new BlockPos(x, y, z);
    if (!level.hasChunkAt(pos)) return 'unloaded';
    const block = level.getBlockState(pos).getBlock();
    return String(Registries.BLOCK.getKey(block));
}

function measure(player, {x, y, z, standX, standZ}) {
    const level = player.level;
    const playerAt = [player.getX(), player.getY(), player.getZ()];
    const hand = String(player.mainHandItem.id);
    const support = blockId(level, [x, y - 1, z]);
    const place = blockId(level, [x, y, z]);
    const mine = blockId(level, [x, y, z + 1]);
    const expected = [standX + 0.5, y, standZ + 0.5];
    const close = playerAt.every((coord, i) =>
        Math.abs(coord - expected[i]) < 0.4);
    return {
        close: close, hand: hand, support: support, place: place, mine: mine,
        playerAt: playerAt, standAt: expected, hitAt: [x + 0.5, y, z + 0.5],
    };
}

function ready(sample) {
    return sample.close && sample.hand === 'minecraft:dirt' &&
        sample.support === 'minecraft:stone' &&
        sample.place === 'minecraft:air' && sample.mine === 'minecraft:dirt';
}

function trace(sample) {
    const summary = JSON.stringify(sample);
    global.oddSpawnClient.log('TRACE former use: ' + summary);
    return summary;
}

global.oddSpawnFormer = {
    closeBook: closeBook, measure: measure, ready: ready, trace: trace,
};
})();
