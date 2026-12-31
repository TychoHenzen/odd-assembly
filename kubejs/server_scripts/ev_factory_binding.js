// Bind only the exact stable custom task, after quest loading and on replacement.
global.oddEvFactoryBinding = (() => {
  var QuestFile = Java.loadClass('dev.ftb.mods.ftbquests.quest.ServerQuestFile')
  var CustomTask = Java.loadClass('dev.ftb.mods.ftbquests.quest.task.CustomTask')
  var Check = Java.loadClass('dev.ftb.mods.ftbquests.quest.task.CustomTask$Check')
  var TASK = '27A216D3E970F6C3'
  var bound = new (Java.loadClass('java.util.IdentityHashMap'))()

  function findTask(file) {
    var iterator = file.getAllObjects().iterator()
    var task = null
    while (iterator.hasNext()) {
      var candidate = iterator.next()
      if (String(candidate.getCodeString()) !== TASK) continue
      if (task || !(candidate instanceof CustomTask)) return null
      task = candidate
    }
    return task
  }

  function attach(task, credit) {
    task.setEnableButton(false)
    task.setMaxProgress(1)
    task.setCheckTimer(20)
    task.setCheck(new JavaAdapter(Check, {
      check: function(data, player) { credit(data) },
    }))
    bound.clear()
    bound.put(task, true)
    console.info('ODD_EV_FACTORY BOUND ' + TASK)
  }

  function bind(credit) {
    var file = QuestFile.INSTANCE
    if (!file || file.isLoading()) return
    var task = findTask(file)
    if (!task || bound.containsKey(task)) return
    attach(task, credit)
  }

  return {bind: bind}
})()
