// Test-only starting conditions; actual controller placement and FTB target are never seeded.
global.oddEvPlayerStart = (() => {
  function site() { return global.oddEvPlayerSite }
  function quests() { return global.oddEvPlayerQuest }
  function require(ok, message) { global.oddEvFactorySite.require(ok, message) }
  function ownerTeam(player) {
    var value = player.server.persistentData.getString('odd_ev_test_owner_team')
    return String(value)
  }
  function ownerStart(player, selected) {
    require(site().name(player) === 'OddTester', 'Wrong owner identity')
    var initial = quests().stage(player, selected === 'locked' ? 'pending' : selected)
    player.server.persistentData.putString('odd_ev_test_owner_team', initial.team)
    if (selected === 'complete') {
      global.oddEvPlayerShop.purchase(player)
      return {player: player, stage: 'owner_unlock', age: 0, selected: selected}
    }
    place(player)
    return {player: player, stage: 'placing', age: 0, selected: selected}
  }
  function place(player) {
    site().setup(player)
    console.info('ODD_EV_PLAYER OWNER_SETUP fixture-only')
  }
  function visitorStart(player) {
    require(site().name(player) === 'OddVisitor', 'Wrong visitor identity')
    var measured = quests().stage(player, 'complete')
    require(!measured.eligible && measured.progress === 0 && measured.team !== ownerTeam(player),
      'Visitor progress or team mismatch')
    global.oddEvPlayerShop.purchase(player)
    return {player: player, stage: 'visitor_unlock', age: 0}
  }
  function restartStart(player, selected) {
    require(site().name(player) === 'OddTester', 'Wrong restart owner')
    require(quests().measure(player).team === ownerTeam(player), 'Restart native team mismatch')
    if (selected === 'restart_pending') {
      quests().unlockPending(player)
      return {player: player, stage: 'restart_pending', age: 0}
    }
    var measured = quests().measure(player)
    require(measured.progress === 1 && measured.complete, 'Completed native target not persisted')
    return {label: 'RESTART_PERSISTED'}
  }
  function afterReceipt(player, action) {
    var measured = quests().measure(player)
    require(measured.progress === 0 && !measured.complete, 'Purchase alone granted factory target')
    if (!measured.eligible) return false
    action(player)
    return true
  }
  function start(player, selected) {
    var shop = global.oddEvPlayerShopProbe
    var starts = {complete: ownerStart, pending: ownerStart, locked: ownerStart, visitor: visitorStart,
      restart_complete: restartStart, restart_pending: restartStart, shop: shop.owner,
      shop_visitor: shop.visitor, shop_restart: shop.restart}
    var handler = starts[selected]
    require(handler, 'Unknown fixture mode')
    return handler(player, selected)
  }
  return {start: start, place: place, afterReceipt: afterReceipt}
})()
