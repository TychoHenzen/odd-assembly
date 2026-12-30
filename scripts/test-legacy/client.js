(() => {
const Quests = Java.loadClass('dev.ftb.mods.ftbquests.client.ClientQuestFile');
const RewardButton = Java.loadClass(
    'dev.ftb.mods.ftbquests.client.gui.quests.RewardButton');
const MouseButton = Java.loadClass(
    'dev.ftb.mods.ftblibrary.ui.input.MouseButton');
const state = {ticks: 0, stage: '', sent: false};
const channel = 'odd_legacy_probe';
function send(player, stage) {
    player.sendData(channel, {stage: stage});
}
function log(message) {
    console.info('ODD_SPAWN_BOUNDARY ' + message);
}
function selected() {
    const file = Quests.INSTANCE;
    if (!file || !file.selfTeamData) return null;
    const selection = global.oddSpawnSelection;
    return selection.selectedReward(file, selection.tiers[1]);
}
function click(entry, index, replay) {
    const book = Quests.openGui(entry.quest, false);
    const reward = entry.rewards[index];
    const button = new RewardButton(book.viewQuestPanel, reward);
    if (replay) reward.onButtonClicked(button, true);
    else button.onClicked(MouseButton.LEFT);
}
function playerUuid(player) {
    return player.getClass().getMethod('m_20148_', []).invoke(player, []);
}
function requireUnclaimed(entry, player) {
    const uuid = playerUuid(player);
    for (let i = 0; i < entry.rewards.length; i++) {
        if (String(entry.data.isRewardClaimed(uuid, entry.rewards[i])) !== 'false') {
            throw new Error('old reward was auto-claimed');
        }
    }
}
function perform(entry, player) {
    if (state.stage === 'old-partial') {
        requireUnclaimed(entry, player);
        click(entry, 1, false);
    }
    if (state.stage === 'new-partial') {
        click(entry, 1, true);
        click(entry, 0, false);
    }
    if (state.stage === 'restart') {
        click(entry, 1, true);
        click(entry, 0, true);
    }
}
NetworkEvents.dataReceived(channel, event => {
    state.stage = String(event.data.getString('stage'));
    if (state.stage === 'failed') log('FAILED legacy server rejected checks');
    if (state.stage === 'passed') log('PERSISTED legacy hosted probe passed');
});
function advance(player) {
    if (state.ticks === 200) send(player, 'start');
    if (!state.stage || state.sent) return;
    if (['passed', 'failed'].includes(state.stage)) return;
    const entry = selected();
    if (!entry || String(entry.data.isCompleted(entry.quest)) !== 'true') return;
    if (!state.acted) {
        perform(entry, player);
        state.acted = state.ticks;
    }
    if (state.ticks - state.acted < 100) return;
    state.sent = true;
    send(player, 'verify');
}
ClientEvents.tick(event => {
    try {
        if (++state.ticks > 6000) throw new Error('legacy probe timed out');
        advance(event.getPlayer());
    } catch (error) {
        state.sent = true;
        log('FAILED ' + error);
    }
});
})();
