(() => {
const tiers = [
    {chapter: 'steam', quest: '7EBF0F45DD8AC3F1',
        rewards: ['2FCE9471898CDAEC'], coins: [['odd:bronze_coin', 9]]},
    {chapter: 'lv', quest: '63AAA4E5929974CF', rewards: ['5FDB99BF4AC46050', '4B5BF7EF56706E00'],
        coins: [['odd:steel_coin', 4], ['odd:bronze_coin', 7]]},
];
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
    const list = quest.getRewards(), rewards = [];
    if (list.size() !== tier.rewards.length) {
        throw new Error(tier.chapter + ' reward list changed');
    }
    tier.rewards.forEach(id => {
        const reward = find(list, r => String(r.getCodeString()) === id);
        if (!reward || !reward.isTeamReward()) throw new Error('reward changed: ' + id);
        rewards.push(reward);
    });
    return {quest: quest, rewards: rewards, tier: tier, data: file.selfTeamData};
}

global.oddSpawnSelection = {tiers: tiers, selectedReward: selectedReward};
})();
