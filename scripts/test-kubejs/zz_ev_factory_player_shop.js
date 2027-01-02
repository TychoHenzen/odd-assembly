// Actual native FTB purchase and reward claim. Fixture supplies only the coin, never the goods or target progress.
global.oddEvPlayerShop = (() => {
  var SHOP = '529792CC39198886', PAYMENT = '0E09A6A09E518E09', REWARD = '04F83E62EF45D7B2'
  var PREREQ = '72838FBE14CE6AC0'
  function cls(name) { return Java.loadClass(name) }
  function need(ok, message) { global.oddEvFactorySite.require(ok, message) }
  function obj(file, id) {
    var iter = file.getAllObjects().iterator(), found = null
    while (iter.hasNext()) {
      var candidate = iter.next()
      if (String(candidate.getCodeString()) !== id) continue
      need(!found, 'Duplicate native object ' + id); found = candidate
    }
    need(found, 'Missing native shop object ' + id); return found
  }
  function actor(player) {
    var name = global.oddEvPlayerSite.name(player)
    need(name === 'OddTester' || name === 'OddVisitor', 'Unexpected shop fixture identity')
    return name
  }
  function objects(player) {
    var team = cls('dev.ftb.mods.ftbquests.quest.TeamData').get(player), file = team.getFile()
    var shop = obj(file, SHOP), task = obj(file, PAYMENT), reward = obj(file, REWARD)
    need(task.getQuest().equals(shop) && reward.getQuest().equals(shop) && task.consumesResources() &&
      Number(task.getMaxProgress()) === 1 && shop.canBeRepeated(), 'Native shop contract changed')
    return {team: team, file: file, shop: shop, task: task, reward: reward, player: player}
  }
  function invCount(player, id) {
    var inventory = global.oddEvCraft.inventory(player), total = 0
    for (var index = 0; index < 36; index++) {
      var stack = global.oddEvCraft.call(inventory, ['getItem', 'm_8020_'], [index])
      if (!global.oddEvCraft.empty(stack) && global.oddEvCraft.id(stack) === id) total += global.oddEvCraft.count(stack)
    }
    return total
  }
  function sample(ctx, label) {
    var factory = global.oddEvPlayerQuest.measure(ctx.player)
    console.info('ODD_EV_PLAYER SHOP_STATE ' + label +
      ' coins=' + invCount(ctx.player, 'odd:titanium_coin') +
      ' goods=' + invCount(ctx.player, 'gtceu:raw_tungstate') +
      ' purchase_completed=' + ctx.team.isCompleted(ctx.shop) +
      ' history=' + ctx.team.getCompletionCount(ctx.shop) +
      ' factory_eligible=' + factory.eligible + ' factory_progress=' + factory.progress)
    return factory
  }
  function prepare(ctx) {
    // The target factory, shop and consuming task are never fixture-written.
    if (!ctx.team.canStartTasks(ctx.shop)) {
      var dependencies = ctx.shop.streamDependencies().toArray()
      need(dependencies.length === 1 && String(dependencies[0].getCodeString()) === PREREQ,
        'Unexpected shop prerequisite')
      ctx.player.server.runCommandSilent('ftbquests change_progress ' + actor(ctx.player) + ' complete ' + PREREQ)
    }
    need(!ctx.team.isLocked() && ctx.team.canStartTasks(ctx.shop) && !ctx.team.isCompleted(ctx.shop),
      'Shop unavailable')
    need(Number(ctx.team.getCompletionCount(ctx.shop)) === 0, 'Fixture shop history already present')
  }
  function pay(ctx) {
    var coin = invCount(ctx.player, 'odd:titanium_coin'), goods = invCount(ctx.player, 'gtceu:raw_tungstate')
    need(!coin && !goods, 'Unexpected initial shop inventory')
    // Same native gate and submit path as SubmitTaskMessage.handle; no mock or task progress setter.
    ctx.file.withPlayerContext(ctx.player, () => ctx.task.submitTask(ctx.team, ctx.player))
    need(!ctx.team.isCompleted(ctx.shop), 'Zero coin completed purchase')
    ctx.player.server.runCommandSilent('give ' + actor(ctx.player) + ' odd:titanium_coin 1')
    need(invCount(ctx.player, 'odd:titanium_coin') === 1, 'Coin fixture failed')
    need(ctx.team.canStartTasks(ctx.shop) && !ctx.team.isLocked(), 'Shop gate lost')
    ctx.file.withPlayerContext(ctx.player, () => ctx.task.submitTask(ctx.team, ctx.player))
    need(ctx.team.isCompleted(ctx.shop) && invCount(ctx.player, 'odd:titanium_coin') === 0,
      'Native purchase/debit failed')
    need(invCount(ctx.player, 'gtceu:raw_tungstate') === goods, 'Goods appeared before reward claim')
    console.info('ODD_EV_PLAYER SHOP_PAID coin=1 debit=1 goods_before_claim=0')
    return sample(ctx, 'paid_unclaimed')
  }
  function claim(ctx) {
    // Same native gate and claim path as ClaimRewardMessage.handle.
    need(ctx.team.isCompleted(ctx.reward.getQuest()), 'Native reward gate absent')
    ctx.team.claimReward(ctx.player, ctx.reward, false)
    need(invCount(ctx.player, 'gtceu:raw_tungstate') === 4 && invCount(ctx.player, 'odd:titanium_coin') === 0,
      'Native paid reward inventory mismatch')
    var count = Number(ctx.team.getCompletionCount(ctx.shop))
    var eligible = global.oddEvPlayerQuest.measure(ctx.player).eligible
    console.info('ODD_EV_PLAYER SHOP_CLAIM goods=4 history=' + count + ' repeat_completed=' +
      ctx.team.isCompleted(ctx.shop) + ' factory_eligible=' + eligible)
    sample(ctx, 'claimed_reset')
    need(count === 1 && !ctx.team.isCompleted(ctx.shop), 'Repeatable shop history/reset mismatch')
    need(global.oddEvPlayerQuest.measure(ctx.player).progress === 0, 'Claim granted factory target')
  }
  function begin(player) {
    actor(player)
    var ctx = objects(player); prepare(ctx); sample(ctx, 'before_purchase')
    var paid = pay(ctx)
    need(!paid.eligible && paid.progress === 0 && Number(ctx.team.getCompletionCount(ctx.shop)) === 0,
      'Unclaimed purchase unlocked factory')
    return ctx
  }
  function purchase(player) { claim(begin(player)) }
  function history(player) { var ctx = objects(player); return Number(ctx.team.getCompletionCount(ctx.shop)) }
  return {purchase: purchase, begin: begin, claim: claim, history: history, inventoryCount: invCount,
    observe: (player, label) => sample(objects(player), label)}
})()
