(() => {
const Quests = Java.loadClass('dev.ftb.mods.ftbquests.client.ClientQuestFile');
const RewardButton = Java.loadClass(
    'dev.ftb.mods.ftbquests.client.gui.quests.RewardButton');
const MouseButton = Java.loadClass(
    'dev.ftb.mods.ftblibrary.ui.input.MouseButton');
const tiers = () => global.oddSpawnSelection.tiers;
const progress = {index: 0, before: null};
function coinCounts(player, tier) {
    return tier.coins.map(([id]) => player.inventory.count(Ingredient.of(id)));
}

const balanceTier = {coins: [['odd:steel_coin'], ['odd:bronze_coin'],
    ['odd:aluminium_coin']]};
const balance = player => coinCounts(player, balanceTier);

function footprint(before, after) {
    const {wallCount} = global.oddSpawnGeometry;
    const index = progress.index;
    return wallCount(index) === before && wallCount(index + 1) === after;
}
function playerUuid(player) {
    // Same native accessor as the server probe, preserving the UUID object.
    return player.getClass().getMethod('m_20148_', []).invoke(player, []);
}

function startClaim(player, {quest, rewards, tier, data}) {
    if (!data.isCompleted(quest)) return;
    if (rewards.some(r => data.isRewardClaimed(playerUuid(player), r))) {
        throw new Error(tier.chapter + ' was already claimed');
    }
    const {wallCount} = global.oddSpawnGeometry;
    if (wallCount(progress.index) < 0 || wallCount(progress.index + 1) < 0) return;
    if (!footprint(4, 0)) {
        throw new Error(tier.chapter + ' moved the boundary before claiming');
    }
    progress.before = coinCounts(player, tier);
    progress.claimIndex = 0;
    clickReward(quest, rewards[0]);
}

function clickReward(quest, reward) {
    const book = Quests.openGui(quest, false);
    new RewardButton(book.viewQuestPanel, reward).onClicked(MouseButton.LEFT);
}

function firstEvClaim(player, {quest, rewards, tier}) {
    const steelFirst = tier.rewards[0] === '55A609D45B50B100';
    const first = steelFirst ? 'steel' : 'aluminium';
    const {wallCount} = global.oddSpawnGeometry;
    if (wallCount(4) < 0 || wallCount(5) < 0) return;
    if (steelFirst && !footprint(4, 0)) throw new Error('EV steel moved walls before aluminium');
    if (!steelFirst && !footprint(0, 4)) return;
    const exact = (count, i) => count === progress.before[i] + (i === 0 ? tier.coins[i][1] : 0);
    if (!coinCounts(player, tier).every(exact)) return;
    const client = global.oddSpawnClient;
    if (!progress.firstAt) progress.firstAt = client.ticks();
    if (client.ticks() - progress.firstAt < 80) return;
    if (!progress.firstRequested) {
        progress.firstRequested = first;
        client.send(player, 'ev-first-' + first);
    }
    if (!progress.firstVerified) return;
    if (progress.firstVerified !== first) throw new Error('wrong EV first claim acknowledgement');
    client.log('PASS ev first ' + first + ' exact payout and server radius');
    clickReward(quest, rewards[++progress.claimIndex]);
}

function finishClaim(player, {quest, rewards, tier, data}) {
    const reward = rewards[progress.claimIndex];
    if (!data.isRewardClaimed(playerUuid(player), reward)) return;
    if (tier.chapter === 'ev' && progress.claimIndex === 0) {
        return firstEvClaim(player, {quest: quest, rewards: rewards, tier: tier});
    }
    if (!footprint(0, 4)) return;
    if (progress.claimIndex + 1 < rewards.length) {
        return clickReward(quest, rewards[++progress.claimIndex]);
    }
    const after = coinCounts(player, tier);
    const exact = (count, i) => count === progress.before[i] + tier.coins[i][1];
    if (!after.every(exact)) return;
    recordClaim(player, tier);
}

function recordClaim(player, tier) {
    const {log, send} = global.oddSpawnClient;
    log('PASS ' + tier.chapter + ' claimed; walls moved and exact coins paid');
    progress.before = null;
    if (++progress.index === tiers().length) {
        const counts = balance(player);
        if (counts.join(' ') !== '21 16 9') throw new Error('late total balance ' + counts);
        log('BALANCE ' + counts.join(' '));
    }
    send(player, tier.chapter + '-done');
}

function advance(player) {
    const file = Quests.INSTANCE;
    const tier = tiers()[progress.index];
    if (!file || !file.selfTeamData || !tier) return;
    const selected = global.oddSpawnSelection.selectedReward(file, tier);
    if (!progress.before) return startClaim(player, selected);
    finishClaim(player, selected);
}

global.oddSpawnRewards = {
    advance: advance, coinCounts: coinCounts, balance: balance, playerUuid: playerUuid,
    firstVerified: data => { progress.firstVerified = String(data.getString('first')); },
    selections: file => tiers().map(tier =>
        global.oddSpawnSelection.selectedReward(file, tier)),
};
})();
