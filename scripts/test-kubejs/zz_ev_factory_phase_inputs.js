// Test-only World fixture phases; no FTB state is mutated.
(() => {
  function partial(ctx) {
    ctx.require(!ctx.machine.getRecipeLogic().isWorking(), 'Missing hydrogen started recipe')
    if (!ctx.values || ctx.values.stockDust !== 4 || ctx.state.age < 60) return
    ctx.require(ctx.values.stockHydrogen === 0 && ctx.values.bufferTitanium === 0 && ctx.values.bufferAcid === 0,
      'Missing hydrogen produced an output')
    ctx.marker('MISSING_HYDROGEN_NEGATIVE')
    ctx.machine.getRecipeLogic().setWorkingEnabled(false)
    ctx.io.stockTargets(ctx.connection, ctx.state.keys, 0, 0)
    ctx.next('return_stock')
  }

  function returnStock(ctx) {
    if (!ctx.values || ctx.values.stockDust !== 0 || ctx.values.dust !== 4) return
    ctx.io.insert(ctx.connection, ctx.state.keys.hydrogen, 3000)
    ctx.next('baseline')
  }

  function baseline(ctx) {
    if (!ctx.values || ctx.values.dust !== 4 || ctx.values.hydrogen !== 3000) return
    ctx.require(ctx.values.stockDust === 0 && ctx.values.stockHydrogen === 0 &&
      ctx.values.bufferTitanium === 0 && ctx.values.bufferAcid === 0 &&
      ctx.values.titanium === 0 && ctx.values.acid === 0, 'Baseline not empty')
    ctx.require(ctx.io.cellCount(ctx.state.drive, 0, ctx.state.keys.dust) === 4 &&
      ctx.io.cellCount(ctx.state.drive, 1, ctx.state.keys.hydrogen) === 3000, 'Inputs not in actual backing cells')
    ctx.state.attempt = {baseline: ctx.values}
    ctx.io.stockTargets(ctx.connection, ctx.state.keys, 4, 3000)
    ctx.next('stock')
  }

  function stock(ctx) {
    if (!ctx.values) return
    ctx.require(!ctx.probe.advance(ctx.state.attempt, ctx.values, false), 'Credit before native craft')
    if (!ctx.state.attempt.inputStocked) return
    ctx.require(ctx.values.dust === 0 && ctx.values.hydrogen === 0, 'Actual network debit missing')
    ctx.require(ctx.io.cellCount(ctx.state.drive, 0, ctx.state.keys.dust) === 0 &&
      ctx.io.cellCount(ctx.state.drive, 1, ctx.state.keys.hydrogen) === 0, 'Backing cells did not debit')
    ctx.marker('STOCK_FROM_ME dust=4 hydrogen=3000')
    // Remove the real now-empty cells, not the grid. Restore these same objects later.
    ctx.state.cells = ctx.io.remove(ctx.state.drive)
    ctx.machine.getRecipeLogic().setWorkingEnabled(true)
    ctx.next('craft')
  }

  global.oddEvFactoryPhases = global.oddEvFactoryPhases || {}
  Object.assign(global.oddEvFactoryPhases, {partial: partial, return_stock: returnStock, baseline: baseline, stock: stock})
})()
