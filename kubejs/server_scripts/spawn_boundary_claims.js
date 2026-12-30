// Observe the native team item reward, not completion or coins in a wallet.
// Keeping the original reward IDs and FTB payout behavior also supports
// old worlds whose rewards are already, or only partly, claimed.
(() => {
const Quests = Java.loadClass('dev.ftb.mods.ftbquests.quest.ServerQuestFile')
const TeamData = Java.loadClass('dev.ftb.mods.ftbquests.quest.TeamData')
const TIERS = [
  ['steam', '7EBF0F45DD8AC3F1', ['2FCE9471898CDAEC']],
  ['lv', '63AAA4E5929974CF', ['5FDB99BF4AC46050', '4B5BF7EF56706E00']],
  ['mv', '0B2EED99251D0B43', ['5B7947C7E2C15AF2', '1E4FA6C0EE6B14AB']],
  ['hv', '4C4CB97483A98CC7', ['143654CE9E56465B', '5B86DA815DD3A9A5']],
]
let ticks = 0

function find(collection, matches) {
  const values = collection.iterator()
  while (values.hasNext()) {
    const value = values.next()
    if (matches(value)) return value
  }
  return null
}

function tierRewards(file, [chapterName, questId, ids]) {
  const chapter = find(file.getAllChapters(),
    ch => String(ch.getFilename()) === chapterName)
  const quest = chapter && find(chapter.getQuests(),
    q => String(q.getCodeString()) === questId)
  if (!quest) return []
  const rewards = quest.getRewards()
  return ids.map(id => find(rewards, r =>
    String(r.getCodeString()) === id && r.isTeamReward())).filter(r => r)
}

function uuid(player) {
  return player.getClass().getMethod('m_20148_', []).invoke(player, [])
}

function earnedBy(player, file, current) {
  const data = TeamData.get(player)
  if (!data) return current
  const id = uuid(player)
  for (let i = TIERS.length - 1; i >= current; --i) {
    if (tierRewards(file, TIERS[i]).some(r => data.isRewardClaimed(id, r))) {
      return i + 1
    }
  }
  return current
}

function highestClaim(players, file, current) {
  let earned = current
  for (let i = 0; i < players.size(); ++i) {
    earned = earnedBy(players.get(i), file, earned)
  }
  return earned
}

function checkClaims(server) {
  const file = Quests.INSTANCE, boundary = global.oddSpawnBoundary
  if (!file || !boundary) return
  const current = boundary.level(server)
  if (current >= TIERS.length) return
  const earned = highestClaim(server.players, file, current)
  if (earned > current) boundary.advance(server, earned)
}

ServerEvents.tick(event => {
  if (++ticks % 20 === 0) checkClaims(event.server)
})
})();
