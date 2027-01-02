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
    shop().purchase(player)
    need(quests().measure(player).eligible && quests().measure(player).progress === 0, 'Purchase alone granted target')
    return {label: 'SHOP_PAID_AND_FACTORY_ELIGIBLE'}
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
  return {owner: owner, visitor: visitor, restart: restart}
})()
