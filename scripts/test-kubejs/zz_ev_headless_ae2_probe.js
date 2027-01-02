// Native dedicated-server E1 acceptance. No player or Netty actor required.
(() => {
  var state = null
  function need(ok, message) { global.oddEvFactorySite.require(ok, message) }
  function marker() {
    try { return JSON.parse(String(JsonIO.readString('odd-ev-headless-probe.json'))) } catch (error) { return null }
  }
  function start(server) {
    var mode = marker()
    need(mode && mode.scope === 'disposable-local-server' && mode.mode === 'ae2' && !state,
      'Isolated AE2 marker absent')
    need(server.players.size() === 0, 'Refuse fixture on populated server')
    need(server.runCommandSilent('odd_test_origin') === 1, 'Starter origin not verified')
    server.runCommandSilent('forceload add 0 0')
    state = {server: server, age: 0}
    global.oddEvHeadlessAE2.start(server); global.oddEvHeadlessMatrix.start(server)
  }
  function fail(error) { console.error('ODD_EV_HEADLESS FAIL ' + error); state = null }
  function tick() {
    need(++state.age <= 1300 && state.server.players.size() === 0, 'AE2 fixture deadline or unexpected player')
    global.oddEvHeadlessAE2.tick(); global.oddEvHeadlessMatrix.tick(state.server)
    if (!global.oddEvHeadlessAE2.done() || !global.oddEvHeadlessMatrix.done()) return
    console.info('ODD_EV_HEADLESS DONE ae2'); state = null
  }
  ServerEvents.commandRegistry(event => {
    var command = event.commands.literal('odd_test_ev_ae2').requires(source => source.hasPermission(2))
    event.register(command.executes(context => {
      try { start(context.source.server); return 1 } catch (error) { fail(error); return 0 }
    }))
  })
  ServerEvents.tick(event => {
    if (!state) return
    try { tick() } catch (error) { fail(error) }
  })
})()
