// Test-only capture for test-spawn-boundary.ps1.
const Minecraft = Java.loadClass('net.minecraft.client.Minecraft');
const BlockPos = Java.loadClass('net.minecraft.core.BlockPos');
const BuiltInRegistries = Java.loadClass(
    'net.minecraft.core.registries.BuiltInRegistries');
const Quests = Java.loadClass('dev.ftb.mods.ftbquests.client.ClientQuestFile');
const RewardButton = Java.loadClass('dev.ftb.mods.ftbquests.client.gui.quests.RewardButton');
const MouseButton = Java.loadClass('dev.ftb.mods.ftblibrary.ui.input.MouseButton');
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

function samplePositions(radius) {
    const {x, y, z} = state.spawn;
    const low = -radius * 16 - 1;
    const high = (radius + 1) * 16;
    return [
        new BlockPos(x + 8, y, z + high),
        new BlockPos(x + low, y, z + 8),
        new BlockPos(x + 8, y, z + low),
        new BlockPos(x + high, y, z + 8),
    ];
}

function wallCount(radius) {
    return samplePositions(radius).filter(pos => {
        const block = Client.level.getBlockState(pos).getBlock();
        return String(BuiltInRegistries.BLOCK.getKey(block)) === 'compactmachines:wall';
    }).length;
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
    log('READY starting footprint is one chunk and four player-view frames saved');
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
    if (state.failed) return true;
    if (!Client.player || !Client.level) return true;
    return ++state.ticks < 200;
}

function advanceCaptures(boundaryViewer) {
    if (!state.spawn) {
        state.spawn = {
            x: Math.floor(boundaryViewer.getX() / 16) * 16,
            y: Math.floor(boundaryViewer.getY()),
            z: Math.floor(boundaryViewer.getZ() / 16) * 16,
        };
    }
    if (wallCount(0) !== 4) return;
    if (!state.started) startCaptures(boundaryViewer);
    if (state.capturing || state.ticks < state.nextCapture) return;
    captureFrame(boundaryViewer);
}

// The host stages completion via FTB Quests only. Actual reward claiming
// is the normal book click from this connected, non-operator client.
const tiers = [
    {chapter: 'steam', quest: '7EBF0F45DD8AC3F1', reward: '2FCE9471898CDAEC', coins: [['odd:bronze_coin', 9]]},
    {chapter: 'lv', quest: '63AAA4E5929974CF', reward: '5FDB99BF4AC46050',
        coins: [['odd:steel_coin', 4], ['odd:bronze_coin', 6]]},
];

function findQuest(file, tier) {
    const chapters = file.getAllChapters();
    for (let i = 0; i < chapters.size(); i++) {
        const chapter = chapters.get(i);
        if (String(chapter.getFilename()) !== tier.chapter) continue;
        const quests = chapter.getQuests();
        for (let j = 0; j < quests.size(); j++) {
            const quest = quests.get(j);
            if (String(quest.getCodeString()) === tier.quest) return quest;
        }
    }
    throw new Error('quest missing: ' + tier.quest);
}

function coinCounts(player, tier) {
    return tier.coins.map(([id]) => player.getInventory().countItem(Item.of(id).getItem()));
}

function startClaim(player, tier, index, quest, reward, data) {
    if (!data.isCompleted(quest)) return;
    if (data.isRewardClaimed(player.getUUID(), reward)) throw new Error(tier.chapter + ' was already claimed');
    if (wallCount(index) !== 4 || wallCount(index + 1) !== 0) {
        throw new Error(tier.chapter + ' completion changed the boundary before claiming');
    }
    state.beforeCoins = coinCounts(player, tier);
    const book = Quests.openGui(quest, false);
    new RewardButton(book.viewQuestPanel, reward).onClicked(MouseButton.LEFT);
    state.claimSent = true;
}

function advanceRewards(player) {
    const file = Quests.INSTANCE;
    if (!file || !file.selfTeamData) return;
    const data = file.selfTeamData;
    const index = state.tier || 0;
    if (index >= tiers.length) return;
    const tier = tiers[index];
    const quest = findQuest(file, tier);
    const rewards = quest.getRewards();
    if (rewards.size() !== 1) throw new Error(tier.chapter + ' reward list changed');
    const reward = rewards.iterator().next();
    if (String(reward.getCodeString()) !== tier.reward) throw new Error(tier.chapter + ' reward ID changed');
    if (!state.claimSent) return startClaim(player, tier, index, quest, reward, data);
    if (!data.isRewardClaimed(player.getUUID(), reward)) return;
    if (wallCount(index) !== 0 || wallCount(index + 1) !== 4) return;
    const after = coinCounts(player, tier);
    if (!after.every((count, i) => count === state.beforeCoins[i] + tier.coins[i][1])) return;
    log('PASS ' + tier.chapter + ' claimed; old walls removed, new walls visible, exact coin reward');
    state.tier = index + 1;
    state.claimSent = false;
    if (state.tier === tiers.length) log('DONE 1 to 9 to 25 chunks through real quest reward claims');
}

function tick() {
    if (waitForCapture()) return;
    try {
        if (state.ticks > 14000) throw new Error('timed out waiting for spawn evidence');
        if (state.index < directions.length) advanceCaptures(Client.player);
        else advanceRewards(Client.player);
    } catch (error) {
        state.failed = true;
        log(`FAILED ${error}`);
    }
}

ClientEvents.tick(tick);
