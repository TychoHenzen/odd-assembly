// Test-only World fixture phases; no FTB state is mutated.
(() => {
  function dust(ctx) { return ctx.io.batch().inputs.dust.amount }
  function oxygen(ctx) { return ctx.io.batch().inputs.oxygen.amount }
  function partial(ctx) {
    ctx.require(!ctx.machine.getRecipeLogic().isWorking(), 'Missing oxygen started recipe')
    if (!ctx.values || ctx.values.stockDust !== dust(ctx) || ctx.state.age < 60) return
    ctx.counts(Object.assign({stockOxygen: 0}, ctx.io.outputs(0, true)), 'Missing oxygen produced an output')
    ctx.marker('MISSING_OXYGEN_NEGATIVE')
    ctx.machine.getRecipeLogic().setWorkingEnabled(false)
    ctx.io.stockTargets(ctx.connection, ctx.state.keys, [0, 0])
    ctx.next('return_stock')
  }

  function returnStock(ctx) {
    if (!ctx.values || ctx.values.stockDust !== 0 || ctx.values.dust !== dust(ctx)) return
    ctx.io.insert(ctx.connection, ctx.state.keys.oxygen, oxygen(ctx))
    ctx.next('baseline')
  }

  function baseline(ctx) {
    if (!ctx.values || ctx.values.dust !== dust(ctx) || ctx.values.oxygen !== oxygen(ctx)) return
    ctx.counts(Object.assign({stockDust: 0, stockOxygen: 0}, ctx.io.outputs(0), ctx.io.outputs(0, true)),
      'Baseline not empty')
    ctx.require(ctx.io.cellCount(ctx.state.drive, 0, ctx.state.keys.dust) === dust(ctx), 'Item cell input missing')
    ctx.require(ctx.io.cellCount(ctx.state.drive, 1, ctx.state.keys.oxygen) === oxygen(ctx), 'Fluid cell input missing')
    ctx.state.attempt = {baseline: ctx.values}
    ctx.io.stockTargets(ctx.connection, ctx.state.keys, ctx.io.inputAmounts())
    ctx.next('stock')
  }

  function stock(ctx) {
    if (!ctx.values) return
    ctx.require(!ctx.probe.advance(ctx.state.attempt, ctx.values, false), 'Credit before native craft')
    if (!ctx.state.attempt.inputStocked) return
    ctx.counts({dust: 0, oxygen: 0}, 'Actual network debit missing')
    ctx.require(ctx.io.cellCount(ctx.state.drive, 0, ctx.state.keys.dust) === 0, 'Backing item cell did not debit')
    ctx.require(ctx.io.cellCount(ctx.state.drive, 1, ctx.state.keys.oxygen) === 0, 'Backing fluid cell did not debit')
    ctx.marker('STOCK_FROM_ME ' + ctx.io.batch().inputMarker)
    // Remove the real now-empty cells, not the grid. Restore these same objects later.
    ctx.state.cells = ctx.io.remove(ctx.state.drive)
    ctx.machine.getRecipeLogic().setWorkingEnabled(true)
    ctx.next('craft')
  }

  global.oddEvFactoryPhases = global.oddEvFactoryPhases || {}
  Object.assign(global.oddEvFactoryPhases, {
    partial: partial, return_stock: returnStock, baseline: baseline, stock: stock,
  })
})()
