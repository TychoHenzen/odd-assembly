// Cheap actual shop-only route on the existing offline fixture connection; no EV batch or GUI claim.
global.oddEvPlayerShopProbe = (() => {
  function need(ok, message) { global.oddEvFactorySite.require(ok, message) }
  function quests() { return global.oddEvPlayerQuest }
  function shop() { return global.oddEvPlayerShop }
  function owner(player) {
    need(global.oddEvPlayerSite.name(player) === 'OddTester', 'Wrong actual shop owner')
    var initial = quests().stage(player, 'pending')
    need(!initial.eligible && initial.progress === 0, 'Factory eligible before real shop')
    player.server.persistentData.putString('odd_ev_test_shop_team', initial.team)
    var context = shop().begin(player)
    return {player: player, context: context, stage: 'shop_paid', age: 0}
  }
  function paid(state) {
    var player = state.player, measured = quests().measure(player)
    need(!measured.eligible && measured.progress === 0 && shop().history(player) === 0,
      'Unclaimed purchase unlocked factory during native ticks')
    if (state.age < 40) return false
    shop().observe(player, 'paid_unclaimed_40_ticks')
    shop().claim(state.context)
    return true
  }
  function unlocked(player) {
    var measured = quests().measure(player)
    need(measured.progress === 0 && shop().history(player) === 1, 'Purchase alone granted target')
    if (!measured.eligible) return false
    shop().observe(player, 'claimed_unlocked')
    return true
  }
  function advance(state, next, complete) {
    if (state.stage === 'shop_paid') {
      if (paid(state)) next('shop_unlock')
      return true
    }
    if (state.stage !== 'shop_unlock') return false
    if (unlocked(state.player)) complete(state.player, 'SHOP_PAID_AND_FACTORY_ELIGIBLE')
    return true
  }
  function visitor(player) {
    var measured = quests().measure(player)
    var team = String(player.server.persistentData.getString('odd_ev_test_shop_team'))
    need(global.oddEvPlayerSite.name(player) === 'OddVisitor' && measured.team !== team, 'Wrong shop visitor identity')
    need(measured.progress === 0 && shop().history(player) === 0, 'Another team received purchase')
    return {label: 'SHOP_VISITOR_ZERO'}
  }
  function restart(player) {
    var measured = quests().measure(player)
    var team = String(player.server.persistentData.getString('odd_ev_test_shop_team'))
    need(global.oddEvPlayerSite.name(player) === 'OddTester' && measured.team === team, 'Wrong persisted shop team')
    shop().observe(player, 'after_restart')
    need(shop().history(player) === 1 && measured.eligible && measured.progress === 0, 'Shop receipt not persisted')
    need(shop().inventoryCount(player, 'gtceu:raw_tungstate') === 4 &&
      shop().inventoryCount(player, 'odd:titanium_coin') === 0, 'Claimed goods/coin state not persisted')
    return {label: 'SHOP_RESTART_PERSISTED'}
  }
  return {owner: owner, advance: advance, visitor: visitor, restart: restart}
})()
