// Real connected player, real inventory negative and native receipt/eligibility readback.
global.oddEvPlayerProof = (() => {
  function need(ok, message) { global.oddEvFactorySite.require(ok, message) }
  function measure(player) { return global.oddEvPlayerQuest.measure(player) }
  function count(player) { return global.oddEvPlayerShop.inventoryCount(player, 'gtceu:hot_titanium_ingot') }
  function heldStart(player) {
    need(count(player) === 0 && measure(player).progress === 0, 'Unexpected pre-batch target or inventory')
    player.server.runCommandSilent('give OddTester gtceu:hot_titanium_ingot 1')
    need(count(player) === 1, 'Real held output negative fixture failed')
  }
  function heldTick(player, age) {
    need(count(player) === 1 && measure(player).progress === 0, 'Mere output possession granted target')
    if (age < 80) return false
    player.server.runCommandSilent('clear OddTester gtceu:hot_titanium_ingot 1')
    need(count(player) === 0, 'Held output test cleanup failed')
    console.info('ODD_EV_PLAYER HELD_OUTPUT_NEGATIVE')
    global.oddEvFactoryNativeProbe.beginOwned(); return true
  }
  function beforeBank(player, mode) {
    var probe = global.oddEvFactoryNativeProbe, phase = probe.phase()
    var early = ['form','disconnected','grid','manual','partial','return_stock','baseline','stock','craft','blocked']
    if (mode === 'locked' || mode === 'pending' || early.indexOf(phase) >= 0) {
      need(measure(player).progress === 0, 'Target credited before actual eligible receipt')
    }
  }
  function unlockByPurchase(player, measured) {
    need(!measured.eligible && measured.progress === 0 && !measured.complete, 'Locked gate credited on native receipt')
    console.info('ODD_EV_PLAYER NATIVE_BANKED_LOCKED_GATE_ZERO')
    global.oddEvPlayerShop.purchase(player)
    need(measure(player).progress === 0, 'Purchase alone granted factory target')
  }
  return {heldStart: heldStart, heldTick: heldTick, beforeBank: beforeBank, unlockByPurchase: unlockByPurchase}
})()
