(() => {
const Quests = Java.loadClass('dev.ftb.mods.ftbquests.client.ClientQuestFile');
const RewardButton = Java.loadClass(
    'dev.ftb.mods.ftbquests.client.gui.quests.RewardButton');
const state = {};

function receive(data) {
    state.expected = [data.getInt('steel'), data.getInt('bronze')];
    global.oddSpawnGeometry.useServerOrigin(data);
}

function coinsMatch(player, rewards) {
    const actual = global.oddSpawnRewards.coinCounts(player, rewards[1].tier);
    return actual.every((count, i) => count === state.expected[i]);
}

function savedClaims(player, rewards) {
    const uuid = global.oddSpawnRewards.playerUuid(player);
    const claimed = entry => entry.rewards.every(r =>
        entry.data.isRewardClaimed(uuid, r));
    return rewards.every(claimed);
}

function replayReward({quest, rewards}) {
    const book = Quests.openGui(quest, false);
    // Exercise the real network claim path even if the UI disables a retry.
    rewards.forEach(reward => {
        const button = new RewardButton(book.viewQuestPanel, reward);
        reward.onButtonClicked(button, true);
    });
}

function radiusIsReady() {
    const {wallCount} = global.oddSpawnGeometry;
    return wallCount(2) === 4 && wallCount(1) === 0;
}

function checkSaved(player, rewards) {
    if (!savedClaims(player, rewards) || !coinsMatch(player, rewards)) {
        throw new Error('restart lost a claim or changed saved coins');
    }
}

function finish(ticks) {
    if (ticks - state.replayed < 100) return;
    const outer = global.oddSpawnGeometry.wallCount(3);
    if (outer < 0) return;
    if (outer !== 0) throw new Error('outer ring changed on restart');
    state.done = true;
    const proof = 'PERSISTED 25 chunks; repeat claims paid no coins';
    global.oddSpawnClient.log(proof);
}

function ready() {
    return !state.done && Quests.INSTANCE && Quests.INSTANCE.selfTeamData &&
        radiusIsReady();
}

function advance(player, ticks) {
    if (!ready()) return;
    const rewards = global.oddSpawnRewards.selections(Quests.INSTANCE);
    checkSaved(player, rewards);
    if (state.replayed) return finish(ticks);
    rewards.forEach(replayReward);
    state.replayed = ticks;
}

global.oddSpawnRestart = {
    receive: receive, advance: advance,
    requested: () => Boolean(state.expected),
};
})();
