// Test-only World fixture phases; no FTB state is mutated.
(() => {
  function craft(ctx) {
    if (!ctx.values) return
    var nativeRunning = ctx.recipeRunning(ctx.machine)
    ctx.require(!ctx.probe.advance(ctx.state.attempt, ctx.values, nativeRunning), 'Credit with no output cells')
    markStarted(ctx, nativeRunning)
    if (ctx.values.bufferTitanium !== 1 || ctx.values.bufferAcid !== 3000) return
    confirmPending(ctx)
    ctx.counts({titanium: 0, acid: 0}, 'Banked without cells')
    ctx.marker('NATIVE_OUTPUT_PENDING item=1 fluid=3000')
    ctx.next('blocked')
  }

  function markStarted(ctx, nativeRunning) {
    if (!nativeRunning || !ctx.state.attempt.inputConsumed || ctx.state.started) return
    ctx.state.started = true
    ctx.marker('NATIVE_INPUT_CONSUMED dust=4 hydrogen=3000')
  }

  function confirmPending(ctx) {
    ctx.require(ctx.state.started && ctx.state.attempt.itemPending && ctx.state.attempt.fluidPending,
      'Unmatched output buffers')
  }

  function blocked(ctx) {
    if (!ctx.values) return
    ctx.counts({bufferTitanium: 1, bufferAcid: 3000, titanium: 0, acid: 0},
      'Blocked storage did not retain outputs')
    ctx.require(!ctx.probe.advance(ctx.state.attempt, ctx.values, false), 'Credit while outputs pending')
    if (ctx.state.age < 40) return
    ctx.marker('NO_RECEIPT_NEGATIVE')
    ctx.io.install(ctx.state.drive, ctx.state.cells)
    ctx.next('bank')
  }

  function bank(ctx) {
    if (!ctx.values || !ctx.probe.advance(ctx.state.attempt, ctx.values, false)) return
    ctx.require(ctx.io.cellCount(ctx.state.drive, 0, ctx.state.keys.titanium) === 1, 'Backing item receipt missing')
    ctx.require(ctx.io.cellCount(ctx.state.drive, 1, ctx.state.keys.acid) === 3000, 'Backing fluid receipt missing')
    ctx.marker('BANKED_IN_ACTUAL_CELLS item=1 fluid=3000')
    ctx.next('once')
  }

  function firstOnce(ctx) {
    if (ctx.state.age < 60) return
    ctx.require(ctx.values, 'Missing final native values')
    ctx.counts({titanium: 1, acid: 3000}, 'Unexpected duplicate native batch')
    ctx.require(!ctx.machine.getRecipeLogic().isWorking(), 'Unexpected duplicate native batch')
    ctx.marker('ONE_BATCH')
    // Keep the original cells and banked products connected and untouched.
    ctx.machine.getRecipeLogic().setWorkingEnabled(false)
    ctx.io.stockTargets(ctx.connection, ctx.state.keys, [0, 0])
    ctx.io.insert(ctx.connection, ctx.state.keys.dust, 4)
    ctx.io.insert(ctx.connection, ctx.state.keys.hydrogen, 3000)
    ctx.next('ordinary_baseline')
  }

  global.oddEvFactoryPhases = global.oddEvFactoryPhases || {}
  Object.assign(global.oddEvFactoryPhases, {craft: craft, blocked: blocked, bank: bank, once: firstOnce})
})()
