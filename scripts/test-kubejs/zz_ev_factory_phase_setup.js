// Test-only World fixture phases; no FTB state is mutated.
(() => {
  function formed(ctx) {
    if (!ctx.machine || !ctx.machine.isFormed()) return
    ctx.machine.getRecipeLogic().setWorkingEnabled(false)
    ctx.marker('FORMED')
    ctx.next('disconnected')
  }

  function disconnected(ctx) {
    if (ctx.state.age < 40) return
    ctx.require(ctx.probe.connect(ctx.machine) === null, 'Disconnected port appeared linked')
    ctx.require(!ctx.machine.getRecipeLogic().isWorking(), 'Disconnected machine started work')
    ctx.marker('DISCONNECTED_NEGATIVE')
    ctx.site.completeGrid(ctx.server)
    ctx.next('grid')
  }

  function grid(ctx) {
    global.oddEvFactoryGridDiagnostic.report(ctx)
    if (!ctx.connection) return
    ctx.state.grid = ctx.connection.grid
    ctx.state.drive = ctx.site.drive(ctx.server)
    ctx.require(ctx.state.drive !== null, 'Missing backing drive')
    ctx.io.install(ctx.state.drive, ctx.io.newCells())
    ctx.next('manual')
  }

  function depositOutputs(ctx, action) {
    ctx.io.eachOutput((name, spec) => action(ctx.connection, ctx.state.keys[name], spec.amount))
  }
  function manual(ctx) {
    if (!ctx.values || ctx.state.age < 20) return
    ctx.counts(Object.assign({stockDust: 0, stockOxygen: 0}, ctx.io.outputs(0), ctx.io.outputs(0, true)),
      'Unexpected stock or output before actual input')
    ctx.state.manualAttempt = {baseline: ctx.values}
    depositOutputs(ctx, ctx.io.insert)
    ctx.next('manual_hold')
  }
  function manualHold(ctx) {
    if (!ctx.values) return
    ctx.counts(Object.assign(ctx.io.outputs(1), ctx.io.outputs(0, true)), 'Manual storage deposit changed')
    ctx.io.checkOutputCells(ctx, 1)
    ctx.require(!ctx.probe.advance(ctx.state.manualAttempt, ctx.values, false), 'Manual output gave native witness')
    ctx.require(ctx.state.manualAttempt.invalid, 'Manual output did not invalidate unearned attempt')
    ctx.require(!ctx.machine.getRecipeLogic().isWorking(), 'Manual deposit started recipe')
    if (ctx.state.age < 40) return
    depositOutputs(ctx, ctx.io.extract)
    ctx.marker('MANUAL_DEPOSIT_NEGATIVE_ALL3')
    ctx.io.stockTargets(ctx.connection, ctx.state.keys, ctx.io.inputAmounts())
    ctx.io.insert(ctx.connection, ctx.state.keys.dust, ctx.io.batch().inputs.dust.amount)
    ctx.machine.getRecipeLogic().setWorkingEnabled(true)
    ctx.next('partial')
  }

  global.oddEvFactoryPhases = global.oddEvFactoryPhases || {}
  Object.assign(global.oddEvFactoryPhases, {form: formed, disconnected: disconnected, grid: grid, manual: manual,
    manual_hold: manualHold})
})()
