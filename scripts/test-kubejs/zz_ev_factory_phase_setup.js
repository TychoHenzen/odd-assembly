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

  function manual(ctx) {
    if (!ctx.values || ctx.state.age < 20) return
    ctx.counts({stockDust: 0, stockHydrogen: 0}, 'Unexpected stock before actual input')
    var blank = {baseline: ctx.values}
    ctx.io.insert(ctx.connection, ctx.state.keys.titanium, 1)
    ctx.io.insert(ctx.connection, ctx.state.keys.acid, 3000)
    var deposited = ctx.probe.snapshot(ctx.connection)
    ctx.require(deposited, 'Manual test storage snapshot missing')
    ctx.require(deposited.titanium === ctx.values.titanium + 1, 'Manual item storage deposit missing')
    ctx.require(deposited.acid === ctx.values.acid + 3000, 'Manual fluid storage deposit missing')
    ctx.require(!ctx.probe.advance(blank, deposited, false), 'Manual output gave native witness')
    ctx.require(!ctx.machine.getRecipeLogic().isWorking(), 'Manual deposit started recipe')
    ctx.io.extract(ctx.connection, ctx.state.keys.titanium, 1)
    ctx.io.extract(ctx.connection, ctx.state.keys.acid, 3000)
    ctx.marker('MANUAL_DEPOSIT_NEGATIVE')
    ctx.io.stockTargets(ctx.connection, ctx.state.keys, [4, 3000])
    ctx.io.insert(ctx.connection, ctx.state.keys.dust, 4)
    ctx.machine.getRecipeLogic().setWorkingEnabled(true)
    ctx.next('partial')
  }

  global.oddEvFactoryPhases = global.oddEvFactoryPhases || {}
  Object.assign(global.oddEvFactoryPhases, {form: formed, disconnected: disconnected, grid: grid, manual: manual})
})()
