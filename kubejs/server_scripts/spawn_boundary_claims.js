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
  // The EV hull also pays steel; only the designated aluminium reward opens EV.
  ['ev', '516C151CB81E4F57', ['457E605B6105C211']],
]
let ticks = 0
function chapterNamed(file, name) {
  const values = file.getAllChapters().iterator()
  let value
  while (values.hasNext()) {
    value = values.next()
    if (String(value.getFilename()) === name) return value
  }
  return null
}
function objectByCode(collection, id) {
  const values = collection.iterator()
  let value
  while (values.hasNext()) {
    value = values.next()
    if (String(value.getCodeString()) === id) return value
  }
  return null
}
function claimedReward(quest, rewardId, claimant) {
  const reward = objectByCode(quest.getRewards(), rewardId)
  return reward && reward.isTeamReward() &&
    claimant.data.isRewardClaimed(claimant.id, reward)
}
function hasClaim(quest, ids, claimant) {
  for (let i = 0; i < ids.length; ++i) {
    if (claimedReward(quest, ids[i], claimant)) return true
  }
  return false
}

function tierClaimed(file, tier, claimant) {
  const chapter = chapterNamed(file, tier[0])
  if (!chapter) return false
  const quest = objectByCode(chapter.getQuests(), tier[1])
  return quest && hasClaim(quest, tier[2], claimant)
}

function uuid(player) {
  return player.getClass().getMethod('m_20148_', []).invoke(player, [])
}

function earnedBy(player, file, current) {
  const data = TeamData.get(player)
  if (!data) return current
  const claimant = {data: data, id: uuid(player)}
  for (let i = TIERS.length - 1; i >= current; --i) {
    if (tierClaimed(file, TIERS[i], claimant)) {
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

function reconcileClaims(server, boundary, earned) {
  if (!boundary.initialized(server)) return boundary.ensure(server, earned)
  if (earned > boundary.level(server)) boundary.advance(server, earned)
}

function checkClaims(server) {
  const file = Quests.INSTANCE, boundary = global.oddSpawnBoundary
  if (!file || !boundary || !server.players.size()) return
  const current = boundary.level(server)
  const earned = highestClaim(server.players, file, current)
  reconcileClaims(server, boundary, earned)
}

PlayerEvents.loggedIn(event => {
  const file = Quests.INSTANCE, boundary = global.oddSpawnBoundary
  if (!file || !boundary) return
  const player = event.player, server = player.server
  const earned = earnedBy(player, file, boundary.level(server))
  boundary.ensure(server, earned)
})

ServerEvents.tick(event => {
  if (++ticks % 20 === 0) checkClaims(event.server)
})
})();
