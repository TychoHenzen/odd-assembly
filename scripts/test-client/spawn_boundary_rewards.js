(() => {
const Quests = Java.loadClass('dev.ftb.mods.ftbquests.client.ClientQuestFile');
const RewardButton = Java.loadClass(
    'dev.ftb.mods.ftbquests.client.gui.quests.RewardButton');
const MouseButton = Java.loadClass(
    'dev.ftb.mods.ftblibrary.ui.input.MouseButton');
// Expected coin deltas from protected quest exports at cd34a760,
// independent of the server claim implementation.
const tiers = [
    {chapter: 'steam', quest: '7EBF0F45DD8AC3F1',
        reward: '2FCE9471898CDAEC', coins: [['odd:bronze_coin', 9]]},
    {chapter: 'lv', quest: '63AAA4E5929974CF', reward: '5FDB99BF4AC46050',
        coins: [['odd:steel_coin', 4], ['odd:bronze_coin', 7]]},
];
const progress = {index: 0, before: null};
function find(list, matches) {
    let candidate;
    for (let i = 0; i < list.size(); i++) {
        candidate = list.get(i);
        if (matches(candidate)) return candidate;
    }
    return null;
}

function selectedReward(file, tier) {
    const chapter = find(file.getAllChapters(),
        c => String(c.getFilename()) === tier.chapter);
    const quest = chapter && find(chapter.getQuests(),
        q => String(q.getCodeString()) === tier.quest);
    if (!quest) throw new Error('quest missing: ' + tier.quest);
    const rewards = quest.getRewards();
    if (rewards.size() !== 1) {
        throw new Error(tier.chapter + ' reward list changed');
    }
    const reward = rewards.iterator().next();
    if (String(reward.getCodeString()) !== tier.reward) {
        throw new Error(tier.chapter + ' reward ID changed');
    }
    return {quest: quest, reward: reward, tier: tier, data: file.selfTeamData};
}

function coinCounts(player, tier) {
    return tier.coins.map(([id]) => player.inventory.count(Ingredient.of(id)));
}

function footprint(before, after) {
    const {wallCount} = global.oddSpawnGeometry;
    const index = progress.index;
    return wallCount(index) === before && wallCount(index + 1) === after;
}
function playerUuid(player) {
    // Same native accessor as the server probe, preserving the UUID object.
    return player.getClass().getMethod('m_20148_', []).invoke(player, []);
}

function startClaim(player, {quest, reward, tier, data}) {
    if (!data.isCompleted(quest)) return;
    if (data.isRewardClaimed(playerUuid(player), reward)) {
        throw new Error(tier.chapter + ' was already claimed');
    }
    if (!footprint(4, 0)) {
        throw new Error(tier.chapter + ' moved the boundary before claiming');
    }
    progress.before = coinCounts(player, tier);
    const book = Quests.openGui(quest, false);
    new RewardButton(book.viewQuestPanel, reward).onClicked(MouseButton.LEFT);
}

function finishClaim(player, {reward, tier, data}) {
    if (!data.isRewardClaimed(playerUuid(player), reward)) return;
    if (!footprint(0, 4)) return;
    const after = coinCounts(player, tier);
    const exact = (count, i) => count === progress.before[i] + tier.coins[i][1];
    if (!after.every(exact)) return;
    recordClaim(player, tier);
}

function recordClaim(player, tier) {
    const {log, send} = global.oddSpawnClient;
    log('PASS ' + tier.chapter + ' claimed; walls moved and exact coins paid');
    progress.before = null;
    if (++progress.index === 1) send(player, 'steam-done');
    if (progress.index === tiers.length) {
        log('BALANCE ' + coinCounts(player, tier).join(' '));
        send(player, 'lv-done');
    }
}

function advance(player) {
    const file = Quests.INSTANCE;
    const tier = tiers[progress.index];
    if (!file || !file.selfTeamData || !tier) return;
    const selected = selectedReward(file, tier);
    if (!progress.before) return startClaim(player, selected);
    finishClaim(player, selected);
}

global.oddSpawnRewards = {
    advance: advance, coinCounts: coinCounts, playerUuid: playerUuid,
    selections: file => tiers.map(tier => selectedReward(file, tier)),
};
})();
