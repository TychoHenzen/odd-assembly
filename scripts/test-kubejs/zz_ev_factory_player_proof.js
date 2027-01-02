// Real connected player, real inventory negative and native receipt/eligibility readback.
global.oddEvPlayerProof = (() => {
  function need(ok, message) { global.oddEvFactorySite.require(ok, message) }
  function measure(player) { return global.oddEvPlayerQuest.measure(player) }
  function itemOutputs(action) {
    var specs = global.oddEvFactoryBatch.outputs
    Object.keys(specs).forEach(name => { if (!specs[name].fluid) action(specs[name]) })
  }
  function count(player, spec) { return global.oddEvPlayerShop.inventoryCount(player, spec.keyId) }
  function heldStart(player) {
    need(measure(player).progress === 0, 'Unexpected pre-batch target progress')
    itemOutputs(spec => {
      need(count(player, spec) === 0, 'Unexpected held output ' + spec.keyId)
      player.server.runCommandSilent('give OddTester ' + spec.keyId + ' ' + spec.amount)
      need(count(player, spec) === spec.amount, 'Real held output negative fixture failed ' + spec.keyId)
    })
  }
  function heldTick(player, age) {
    need(measure(player).progress === 0, 'Mere output possession granted target')
    itemOutputs(spec => need(count(player, spec) === spec.amount, 'Held output changed ' + spec.keyId))
    if (age < 80) return false
    itemOutputs(spec => {
      player.server.runCommandSilent('clear OddTester ' + spec.keyId + ' ' + spec.amount)
      need(count(player, spec) === 0, 'Held output test cleanup failed ' + spec.keyId)
    })
    console.info('ODD_EV_PLAYER HELD_OUTPUT_NEGATIVE_BOTH')
    global.oddEvFactoryNativeProbe.beginOwned(); return true
  }
  function beforeBank(player, mode) {
    var probe = global.oddEvFactoryNativeProbe, phase = probe.phase()
    var early = ['form','disconnected','grid','manual','manual_hold','partial',
      'return_stock','baseline','stock','craft','blocked']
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
  function pendingResult(measured) {
    need(measured.progress === 0 && !measured.eligible && !measured.complete, 'Premature locked task completion')
    return 'PENDING_NATIVE_BANK_NO_CREDIT'
  }
  function credited(measured) {
    if (measured.progress !== 1) return null
    need(measured.complete && measured.eligible, 'Native target completed with wrong prerequisites')
    return 'ACTUAL_OWNER_CREDIT'
  }
  function visitorResult(measured, age) {
    if (age < 80) return null
    need(measured.eligible && measured.progress === 0 && !measured.complete,
      'Eligible visitor received wrong-team credit')
    return 'VISITOR_ZERO'
  }
  function restartResult(measured) {
    if (measured.progress !== 1) return null
    need(measured.complete, 'Pending witness did not complete native quest')
    return 'PENDING_EARNED_RESTART_CREDIT'
  }
  return {heldStart: heldStart, heldTick: heldTick, beforeBank: beforeBank, unlockByPurchase: unlockByPurchase,
    pendingResult: pendingResult, credited: credited, visitorResult: visitorResult, restartResult: restartResult}
})()
