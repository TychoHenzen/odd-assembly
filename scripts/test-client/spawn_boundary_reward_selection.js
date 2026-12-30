(() => {
const tiers = [
    {chapter: 'steam', quest: '7EBF0F45DD8AC3F1',
        rewards: ['2FCE9471898CDAEC'], coins: [['odd:bronze_coin', 9]]},
    {chapter: 'lv', quest: '63AAA4E5929974CF',
        rewards: ['5FDB99BF4AC46050', '4B5BF7EF56706E00'],
        coins: [['odd:steel_coin', 4], ['odd:bronze_coin', 7]]},
    {chapter: 'mv', quest: '0B2EED99251D0B43',
        rewards: ['5B7947C7E2C15AF2', '1E4FA6C0EE6B14AB'],
        coins: [['odd:aluminium_coin', 2], ['odd:steel_coin', 5]]},
    {chapter: 'hv', quest: '4C4CB97483A98CC7',
        rewards: ['143654CE9E56465B', '5B86DA815DD3A9A5'],
        coins: [['odd:aluminium_coin', 2], ['odd:steel_coin', 9]]},
    {chapter: 'ev', quest: '516C151CB81E4F57',
        rewards: ['55A609D45B50B100', '457E605B6105C211'],
        coins: [['odd:steel_coin', 3], ['odd:aluminium_coin', 5]]},
];
function find(list, matches) {
    let candidate;
    for (let i = 0; i < list.size(); i++) {
        candidate = list.get(i);
        if (matches(candidate)) return candidate;
    }
    return null;
}

function selectedQuest(file, tier) {
    const chapter = find(file.getAllChapters(),
        c => String(c.getFilename()) === tier.chapter);
    const quest = chapter && find(chapter.getQuests(),
        q => String(q.getCodeString()) === tier.quest);
    if (!quest) throw new Error('quest missing: ' + tier.quest);
    return quest;
}

function teamReward(list, id) {
    const reward = find(list, r => String(r.getCodeString()) === id);
    if (!reward || !reward.isTeamReward()) {
        throw new Error('reward changed: ' + id);
    }
    return reward;
}

function selectedReward(file, tier) {
    const quest = selectedQuest(file, tier), list = quest.getRewards();
    if (list.size() !== tier.rewards.length) {
        throw new Error(tier.chapter + ' reward list changed');
    }
    const rewards = tier.rewards.map(id => teamReward(list, id));
    return {
        quest: quest, rewards: rewards, tier: tier, data: file.selfTeamData,
    };
}

global.oddSpawnSelection = {tiers: tiers, selectedReward: selectedReward};
})();
