// Bounded explicit IV storage fixture, using actual native processing counters.
(() => {
  var pending = null, terminal = false, required = 1188
  function native() { return global.oddIvNative }
  function begin(server) {
    global.oddIvSerializer.run(server)
    native().preflight(server)
    var machine = native().make(server, 0, false)
    native().fill(machine.handler)
    native().validRecipe(machine)
    pending = {phase: 'zero', machine: machine, age: 0, total: 0, lastTick: native().serverTick(server), progress: 0}
  }
  function manual(server) {
    var api = native(), machine = api.make(server, 1, false)
    api.fill(machine.handler)
    api.validRecipe(machine)
    return machine
  }
  function switchPhase(server, test, phase) {
    test.machine = phase === 'manual' ? manual(server) : global.oddIvAuto.setup(server)
    test.phase = phase
    test.progress = 0
    test.age = 0
  }
  function zero(server, test) {
    var api = native(), machine = test.machine
    api.need(machine.tile.getProgress() === 0 && machine.tile.getProgressRequired() === 0,
      'No-alternator grid progressed')
    api.need(api.outputEmpty(machine.handler) && api.gridMatches(machine.handler),
      'No-alternator grid consumed or made items')
    if (test.age === 40) {
      console.info('ODD_IV_STORAGE ZERO_ALTERNATORS 40 ticks valid_recipe no_progress no_consumption')
      switchPhase(server, test, 'manual')
    }
  }
  function progress(test) {
    var api = native(), machine = test.machine, observed = machine.tile.getProgress()
    if (observed === 0) {
      api.need(test.progress === 0, 'Native timer reset before completion')
      api.need(test.age <= 120, 'Native timed recipe did not start')
      return
    }
    api.need(machine.tile.getProgressRequired() === required, 'Native required ticks not 1188')
    api.need(observed === test.progress + 1, 'Native processing counter skipped or repeated a tick')
    api.need(api.gridMatches(machine.handler) && observed < required, 'Early native consumption or timer overflow')
    test.progress = observed
    if (observed === required - 1) {
      console.info(`ODD_IV_STORAGE ${test.phase.toUpperCase()}_PRE_FINAL 1187/1188 output=empty`)
    }
  }
  function crafted(server, test) {
    var api = native(), machine = test.machine, phase = test.phase
    api.need(test.progress === required - 1 && machine.tile.getProgress() === 0, 'Native output arrived off timer')
    if (phase === 'auto') global.oddIvAuto.completed(machine)
    api.extractOutput(machine.handler)
    console.info(`ODD_IV_STORAGE ${phase.toUpperCase()}_CRAFTED consumed64k=3 substrate=1 output=1 ticks=1188`)
    if (phase === 'manual') { switchPhase(server, test, 'auto'); return }
    pending = null
    terminal = true
    console.info('ODD_IV_STORAGE DONE')
  }
  function process(server, test) {
    var api = native(), now = api.serverTick(server)
    if (now === test.lastTick) return
    api.need(now === test.lastTick + 1, 'Missed actual server processing tick')
    test.lastTick = now
    api.need(++test.total <= 4000, 'IV storage fixture actual tick deadline')
    ++test.age
    if (test.phase === 'zero') { zero(server, test); return }
    if (!api.outputEmpty(test.machine.handler)) { crafted(server, test); return }
    if (test.phase === 'auto') global.oddIvAuto.beforeCompletion(test.machine)
    progress(test)
  }
  function fail(error) {
    pending = null
    terminal = true
    console.error(`ODD_IV_STORAGE FAIL ${error}`)
  }
  ServerEvents.commandRegistry(event => {
    var command = event.commands.literal('odd_test_iv_storage').requires(source => source.hasPermission(2))
    event.register(command.executes(context => {
      try {
        native().need(pending === null && !terminal, 'IV storage fixture already started')
        console.info('ODD_IV_STORAGE BEGIN')
        begin(context.source.server)
        return 1
      } catch (error) { fail(error); return 0 }
    }))
  })
  ServerEvents.tick(event => {
    if (pending === null) return
    try { process(event.server, pending) } catch (error) { fail(error) }
  })
})()
