// Bind only the exact stable custom tasks, after quest loading and on replacement.
global.oddEvFactoryBinding = (() => {
  var QuestFile = Java.loadClass('dev.ftb.mods.ftbquests.quest.ServerQuestFile')
  var Quest = Java.loadClass('dev.ftb.mods.ftbquests.quest.Quest')
  var CustomTask = Java.loadClass('dev.ftb.mods.ftbquests.quest.task.CustomTask')
  var Check = Java.loadClass('dev.ftb.mods.ftbquests.quest.task.CustomTask$Check')
  var FACTORY = '27A216D3E970F6C3', RECEIPT = '5482C6916169B55A', SHOP = '529792CC39198886'
  var bound = new (Java.loadClass('java.util.IdentityHashMap'))()

  function find(file, id, type) {
    var iterator = file.getAllObjects().iterator(), result = null
    while (iterator.hasNext()) {
      var candidate = iterator.next()
      if (String(candidate.getCodeString()) !== id) continue
      if (result || !(candidate instanceof type)) return null
      result = candidate
    }
    return result
  }

  function attach(task, credit) {
    task.setEnableButton(false)
    task.setMaxProgress(1)
    task.setCheckTimer(20)
    task.setCheck(new JavaAdapter(Check, {
      check: function(data, player) { credit(data) },
    }))
    bound.put(task, true)
    console.info('ODD_EV_FACTORY BOUND ' + task.getCodeString())
  }

  function purchaseReceipt(data, shop) {
    // Repeatable native completion history increments only after the actual reward claim.
    if (data.getProgress() < 1 && data.teamData().getCompletionCount(shop) > 0) data.setProgress(1)
  }

  function bind(credit) {
    var file = QuestFile.INSTANCE
    if (!file || file.isLoading()) return
    var factory = find(file, FACTORY, CustomTask), receipt = find(file, RECEIPT, CustomTask)
    var shop = find(file, SHOP, Quest)
    if (!factory || !receipt || !shop || !shop.canBeRepeated()) return
    if (bound.containsKey(factory) && bound.containsKey(receipt)) return
    bound.clear()
    attach(factory, credit)
    attach(receipt, data => purchaseReceipt(data, shop))
  }

  return {bind: bind}
})()
