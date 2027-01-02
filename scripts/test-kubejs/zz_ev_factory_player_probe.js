// Enabled only by the disposable local client-runner marker.
(() => {
  var state = null
  function site() { return global.oddEvPlayerSite }
  function quests() { return global.oddEvPlayerQuest }
  function require(ok, message) { global.oddEvFactorySite.require(ok, message) }
  function marker(text) { console.info('ODD_EV_PLAYER ' + text) }
  function mode() {
    try { return JSON.parse(String(JsonIO.readString('odd-ev-player-probe.json'))) } catch (error) { return null }
  }
  function complete(player, label) {
    marker('DONE ' + label)
    state = null
    player.sendData('odd_ev_player', {stage: 'done', label: label})
  }
  function fail(player, error) {
    console.error('ODD_EV_PLAYER FAILED ' + error)
    state = null
    player.sendData('odd_ev_player', {stage: 'failed'})
  }
  function hello(player) {
    require(!state, 'Probe already running')
    state = global.oddEvPlayerStart.start(player, mode())
    if (state.label) return complete(player, state.label)
  }
  function next(stage) { state.stage = stage; state.age = 0 }
  function ownerClicked(player) {
    require(site().verifyOwner(player), 'Owner interaction before formation')
    global.oddEvPlayerProof.heldStart(player)
    next('held')
  }
  function handle(player, stage) {
    if (stage === 'hello') return hello(player)
    require(state && site().uuid(state.player).equals(site().uuid(player)), 'Unexpected player stage')
    var transitions = {'placing:placed': () => next('formed'),
      'interacting:clicked': () => ownerClicked(player), 'visitor_interact:clicked': () => next('visitor_wait')}
    var action = transitions[state.stage + ':' + stage]
    require(action, 'Unexpected probe stage ' + stage)
    action()
  }
  function formed(player) {
    if (!site().verifyOwner(player)) return
    marker('ACTUAL_OWNER_FORMED')
    state.stage = 'interacting'
    state.age = 0
    player.sendData('odd_ev_player', {stage: 'interact'})
  }

  function batch(player) {
    global.oddEvPlayerProof.beforeBank(player, state.selected)
    var result = global.oddEvFactoryNativeProbe.result()
    require(result !== 'failed', 'Native infrastructure probe failed')
    if (result !== 'done') return
    var measured = quests().measure(player)
    if (state.selected === 'pending') return complete(player, global.oddEvPlayerProof.pendingResult(measured))
    if (state.selected === 'locked') {
      global.oddEvPlayerProof.unlockByPurchase(player, measured)
      return next('locked_credit')
    }
    credited(player, measured)
  }
  function credited(player, measured) { finish(player, global.oddEvPlayerProof.credited(measured)) }
  function finish(player, label) { if (label) complete(player, label) }
  function resume(player, stage, action) {
    if (global.oddEvPlayerStart.afterReceipt(player, action)) next(stage)
  }
  function tick(player) {
    var limit = state.stage === 'batch' ? 6000 : 240
    require(++state.age < limit, 'Player probe timed out ' + state.stage)
    var proof = global.oddEvPlayerProof
    var actions = {formed: formed, batch: batch,
      visitor_wait: p => finish(p, proof.visitorResult(quests().measure(p), state.age)),
      restart_pending: p => finish(p, proof.restartResult(quests().measure(p))),
      shop_paid: () => { if (global.oddEvPlayerShopProbe.paid(state)) next('shop_unlock') },
      shop_unlock: p => { if (global.oddEvPlayerShopProbe.unlocked(p)) complete(p, 'SHOP_PAID_AND_FACTORY_ELIGIBLE') },
      owner_unlock: p => resume(p, 'placing', global.oddEvPlayerStart.place),
      visitor_unlock: p => resume(p, 'visitor_interact', site().visitor),
      held: p => { if (global.oddEvPlayerProof.heldTick(p, state.age)) next('batch') },
      locked_credit: p => credited(p, quests().measure(p))}
    var action = actions[state.stage]
    if (action) action(player)
  }
  NetworkEvents.dataReceived('odd_ev_player', event => {
    var player = event.player
    if (!site().actualUser(player) || !mode()) return
    try { handle(player, String(event.data.getString('stage'))) } catch (error) { fail(player, error) }
  })
  ServerEvents.tick(event => {
    if (!state) return
    try { tick(state.player) } catch (error) { fail(state.player, error) }
  })
})()
