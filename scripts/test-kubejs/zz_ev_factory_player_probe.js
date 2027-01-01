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
  function ownerStart(player, selected) {
    require(site().name(player) === 'OddTester', 'Wrong owner identity')
    var initial = quests().stage(player, selected)
    player.server.persistentData.putString('odd_ev_test_owner_team', initial.team)
    site().setup(player)
    state = {player: player, stage: 'placing', age: 0, selected: selected}
    marker('OWNER_SETUP team=' + initial.team + ' fixture-only')
  }
  function visitorStart(player) {
    require(site().name(player) === 'OddVisitor', 'Wrong visitor identity')
    var measured = quests().measure(player)
    require(measured.progress === 0 && measured.team !== String(player.server.persistentData.getString('odd_ev_test_owner_team')),
      'Visitor initial progress or team mismatch')
    site().visitor(player)
    state = {player: player, stage: 'visitor_interact', age: 0}
  }
  function restartStart(player, selected) {
    require(site().name(player) === 'OddTester', 'Wrong restart owner')
    require(quests().measure(player).team === String(player.server.persistentData.getString('odd_ev_test_owner_team')),
      'Restart native team mismatch')
    if (selected === 'restart_pending') {
      quests().unlockPending(player)
      state = {player: player, stage: 'restart_pending', age: 0}
      return
    }
    var measured = quests().measure(player)
    require(measured.progress === 1 && measured.complete, 'Completed native target not persisted')
    complete(player, 'RESTART_PERSISTED')
  }
  function hello(player) {
    var selected = mode()
    require(!state, 'Probe already running')
    if (selected === 'complete' || selected === 'pending') return ownerStart(player, selected)
    if (selected === 'visitor') return visitorStart(player)
    if (selected === 'restart_complete' || selected === 'restart_pending') return restartStart(player, selected)
    throw 'Unknown fixture mode'
  }
  function handle(player, stage) {
    if (stage === 'hello') return hello(player)
    require(state && site().uuid(state.player).equals(site().uuid(player)), 'Unexpected player stage')
    if (state.stage === 'placing' && stage === 'placed') {
      state.stage = 'formed'
      state.age = 0
      return
    }
    if (state.stage === 'interacting' && stage === 'clicked') {
      require(site().verifyOwner(player), 'Owner interaction before formation')
      global.oddEvFactoryNativeProbe.beginOwned()
      state.stage = 'batch'
      state.age = 0
      return
    }
    if (state.stage === 'visitor_interact' && stage === 'clicked') {
      state.stage = 'visitor_wait'
      state.age = 0
      return
    }
    throw 'Unexpected probe stage ' + stage
  }
  function formed(player) {
    if (!site().verifyOwner(player)) return
    marker('ACTUAL_OWNER_FORMED')
    state.stage = 'interacting'
    state.age = 0
    player.sendData('odd_ev_player', {stage: 'interact'})
  }
  function batch(player) {
    var result = global.oddEvFactoryNativeProbe.result()
    require(result !== 'failed', 'Native infrastructure probe failed')
    if (result !== 'done') return
    var measured = quests().measure(player)
    if (state.selected === 'pending') {
      require(measured.progress === 0 && !measured.eligible && !measured.complete, 'Premature locked task completion')
      return complete(player, 'PENDING_NATIVE_BANK_NO_CREDIT')
    }
    if (measured.progress !== 1) return
    require(measured.complete && measured.eligible, 'Native target completed with wrong prerequisites')
    complete(player, 'ACTUAL_OWNER_CREDIT')
  }
  function tick(player) {
    require(++state.age < (state.stage === 'batch' ? 6000 : 240), 'Player probe timed out ' + state.stage)
    if (state.stage === 'formed') return formed(player)
    if (state.stage === 'batch') return batch(player)
    if (state.stage === 'visitor_wait' && state.age >= 80) {
      require(quests().measure(player).progress === 0, 'Visitor received wrong-team credit')
      return complete(player, 'VISITOR_ZERO')
    }
    if (state.stage === 'restart_pending' && quests().measure(player).progress === 1) {
      require(quests().measure(player).complete, 'Pending witness did not complete native quest')
      return complete(player, 'PENDING_EARNED_RESTART_CREDIT')
    }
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
