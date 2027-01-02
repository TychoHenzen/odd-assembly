// Hosted World fixture: infrastructure E2 only. No FTB task or team progress is granted.
(() => {
  var state = null, result = "idle"
  function site() { return global.oddEvFactorySite }
  function io() { return global.oddEvFactoryFixtureIO }
  function probe() { return global.oddEvFactoryTelemetry }
  function require(condition, message) { site().require(condition, message) }

  function begin(server) {
    site().shell(server)
    beginState()
  }

  function beginState() {
    require(state === null, "EV factory test already running")
    result = "running"
    state = {phase: "form", ticks: 0, age: 0, keys: io().keys()}
    console.info("ODD_EV_FACTORY_TEST BEGIN")
  }

  function next(phase) {
    state.phase = phase
    state.age = 0
  }

  function marker(name) { console.info('ODD_EV_FACTORY_TEST ' + name) }

  function recipeRunning(machine) {
    var logic = machine.getRecipeLogic()
    var recipe = logic.getLastOriginRecipe()
    var id = recipe ? String(recipe.id) : ''
    return logic.isWorking() && id === 'gtceu:electric_blast_furnace/titanium_trifluoride_separation'
  }

  function finish() { state = null; result = "done" }

  function checkCounts(values, expected, message) {
    Object.keys(expected).forEach(key => require(values[key] === expected[key], message + ': ' + key))
  }

  function context(server, machine, connection) {
    var values = connection && state.phase !== 'grid' ? probe().snapshot(connection) : null
    return {state: state, server: server, machine: machine, connection: connection,
      values: values, counts: (expected, message) => checkCounts(values, expected, message),
      site: site(), io: io(), probe: probe(), next: next, marker: marker,
      require: require, recipeRunning: recipeRunning, finish: finish}
  }

  function dispatch(ctx) {
    var handler = global.oddEvFactoryPhases[ctx.state.phase]
    if (!handler) throw 'Unknown EV factory phase ' + ctx.state.phase
    return handler(ctx)
  }

  function tick(server) {
    require(++state.ticks < 3800, 'Timed out EV factory phase ' + state.phase)
    state.age++
    var machine = site().machine(server)
    if (state.phase === 'form' || state.phase === 'disconnected') {
      return dispatch(context(server, machine, null))
    }
    var connection = probe().connect(machine)
    if (state.phase === 'grid') return dispatch(context(server, machine, connection))
    require(connection && connection.grid.equals(state.grid), 'Actual ME grid changed')
    io().supplyPower(server)
    return dispatch(context(server, machine, connection))
  }

  // Test-only client integration calls this after verified actual player ownership.
  global.oddEvFactoryNativeProbe = {beginOwned: beginState, result: () => result, phase: () => state && state.phase}

  ServerEvents.commandRegistry(event => {
    event.register(event.commands.literal('odd_test_ev_factory')
      .requires(source => source.hasPermission(2)).executes(context => {
        try {
          require(state === null, 'EV factory test already running')
          begin(context.source.server)
          return 1
        } catch (error) {
          state = null
          result = "failed"
          console.error('ODD_EV_FACTORY_TEST FAIL ' + error)
          return 0
        }
      }))
  })
  ServerEvents.tick(event => {
    if (!state) return
    try { tick(event.server) } catch (error) {
      state = null
      result = "failed"
      console.error('ODD_EV_FACTORY_TEST FAIL ' + error)
    }
  })
})()
