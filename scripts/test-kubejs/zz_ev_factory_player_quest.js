// Fixture-only FTB preconditions and readback. Never writes the target task or quest.
global.oddEvPlayerQuest = (() => {
  var File = Java.loadClass('dev.ftb.mods.ftbquests.quest.ServerQuestFile')
  var TeamData = Java.loadClass('dev.ftb.mods.ftbquests.quest.TeamData')
  var FACTORY = '0DB11647E32E6279', TASK = '27A216D3E970F6C3', LAST = '529792CC39198886'

  function require(ok, message) { global.oddEvFactorySite.require(ok, message) }
  function lookup() {
    var quest = null, task = null, iterator = File.INSTANCE.getAllObjects().iterator()
    while (iterator.hasNext()) {
      var candidate = iterator.next(), id = String(candidate.getCodeString())
      if (id === FACTORY) quest = candidate
      if (id === TASK) task = candidate
    }
    require(quest && task, 'Exact factory quest/task missing')
    return {quest: quest, task: task}
  }

  function measure(player) {
    var objects = lookup(), team = TeamData.get(player)
    require(team, 'Native player team absent')
    return {team: String(team.getTeamId()), progress: Number(team.getProgress(objects.task)),
      eligible: team.canStartTasks(objects.quest), complete: team.isCompleted(objects.quest)}
  }

  function seedOne(player, id, mode) {
    require(id !== FACTORY && id !== TASK, 'Fixture must never mark factory or target')
    if (mode === 'pending' && id === LAST) return
    var actor = global.oddEvPlayerSite.name(player)
    require(actor === 'OddTester' || actor === 'OddVisitor', 'Unexpected fixture team identity')
    player.server.runCommandSilent('ftbquests change_progress ' + actor + ' complete ' + id)
  }

  function seedOtherTasks(player, list, mode) {
    var seenLast = false
    for (var index = 0; index < list.length; ++index) {
      var id = String(list[index].getCodeString())
      if (id === LAST) seenLast = true
      seedOne(player, id, mode)
    }
    require(seenLast, 'Exact last prerequisite missing')
  }

  function stage(player, mode) {
    var objects = lookup(), list = objects.quest.streamDependencies().toArray()
    require(list.length === 20, 'Factory prerequisite count changed')
    seedOtherTasks(player, list, mode)
    var measured = measure(player)
    require(measured.progress === 0 && measured.eligible === (mode !== 'pending'), 'Fixture eligibility mismatch')
    console.info('ODD_EV_PLAYER_PRECONDITION seeded other tasks only mode=' + mode)
    return measured
  }

  function unlockPending(player) {
    require(!measure(player).eligible && measure(player).progress === 0, 'Pending restart precondition mismatch')
    player.server.runCommandSilent('ftbquests change_progress OddTester complete ' + LAST)
    require(measure(player).eligible, 'Final unrelated prerequisite not completed')
  }

  return {measure: measure, stage: stage, unlockPending: unlockPending}
})()
