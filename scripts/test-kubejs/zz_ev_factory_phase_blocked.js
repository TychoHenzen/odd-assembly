// Test-only World fixture phases; no FTB state is mutated.
(() => {
  function craft(ctx) {
    if (!ctx.values) return
    var nativeRunning = ctx.recipeRunning(ctx.machine)
    ctx.require(!ctx.probe.advance(ctx.state.attempt, ctx.values, nativeRunning), 'Credit with no output cells')
    markStarted(ctx, nativeRunning)
    var buffers = ctx.io.outputs(1, true)
    if (!Object.keys(buffers).every(name => ctx.values[name] === buffers[name])) return
    confirmPending(ctx)
    ctx.counts(ctx.io.outputs(0), 'Banked without cells')
    ctx.marker('NATIVE_OUTPUT_PENDING ' + ctx.io.batch().outputMarker)
    ctx.next('blocked')
  }

  function markStarted(ctx, nativeRunning) {
    if (!nativeRunning || !ctx.state.attempt.inputConsumed || ctx.state.started) return
    ctx.state.started = true
    ctx.marker('NATIVE_INPUT_CONSUMED ' + ctx.io.batch().inputMarker)
  }

  function confirmPending(ctx) {
    ctx.require(ctx.state.started, 'Missing native input consumption')
    ctx.io.eachOutput(name => ctx.require(ctx.state.attempt.receipts[name].pending, 'Unmatched buffer ' + name))
  }

  function blocked(ctx) {
    if (!ctx.values) return
    ctx.counts(Object.assign(ctx.io.outputs(1, true), ctx.io.outputs(0)),
      'Blocked storage did not retain outputs')
    ctx.require(!ctx.probe.advance(ctx.state.attempt, ctx.values, false), 'Credit while outputs pending')
    if (ctx.state.age < 40) return
    ctx.marker('NO_RECEIPT_NEGATIVE')
    ctx.io.install(ctx.state.drive, ctx.state.cells)
    ctx.next('bank')
  }

  function bank(ctx) {
    if (!ctx.values || !ctx.probe.advance(ctx.state.attempt, ctx.values, false)) return
    ctx.io.checkOutputCells(ctx, 1)
    ctx.marker('BANKED_IN_ACTUAL_CELLS ' + ctx.io.batch().outputMarker)
    ctx.next('once')
  }

  function firstOnce(ctx) {
    if (ctx.state.age < 60) return
    ctx.require(ctx.values, 'Missing final native values')
    ctx.counts(ctx.io.outputs(1), 'Unexpected duplicate native batch')
    ctx.require(!ctx.machine.getRecipeLogic().isWorking(), 'Unexpected duplicate native batch')
    ctx.marker('ONE_BATCH')
    // Keep the original cells and banked products connected and untouched.
    ctx.machine.getRecipeLogic().setWorkingEnabled(false)
    ctx.io.stockTargets(ctx.connection, ctx.state.keys, [0, 0])
    ctx.io.insert(ctx.connection, ctx.state.keys.dust, ctx.io.batch().inputs.dust.amount)
    ctx.io.insert(ctx.connection, ctx.state.keys.oxygen, ctx.io.batch().inputs.oxygen.amount)
    ctx.next('ordinary_baseline')
  }

  global.oddEvFactoryPhases = global.oddEvFactoryPhases || {}
  Object.assign(global.oddEvFactoryPhases, {craft: craft, blocked: blocked, bank: bank, once: firstOnce})
})()
