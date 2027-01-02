// Test-only World fixture phases; no FTB state is mutated.
(() => {
  function ordinaryBaseline(ctx) {
    var inputs = ctx.io.batch().inputs
    if (!ctx.values || ctx.values.dust !== inputs.dust.amount || ctx.values.oxygen !== inputs.oxygen.amount) return
    ctx.counts(Object.assign(ctx.io.outputs(1), ctx.io.outputs(0, true), {stockDust: 0, stockOxygen: 0}),
      'Connected-cell ordinary baseline changed')
    ctx.require(ctx.io.cellCount(ctx.state.drive, 0, ctx.state.keys.dust) === inputs.dust.amount,
      'Ordinary item input missing')
    ctx.require(ctx.io.cellCount(ctx.state.drive, 1, ctx.state.keys.oxygen) === inputs.oxygen.amount,
      'Ordinary fluid input missing')
    ctx.state.attempt = {baseline: ctx.values}
    ctx.state.ordinary = {ticks: {}, allTick: null, started: false, finished: false}
    ctx.io.stockTargets(ctx.connection, ctx.state.keys, ctx.io.inputAmounts())
    ctx.next('ordinary_stock')
  }

  function ordinaryStock(ctx) {
    if (!ctx.values) return
    ctx.require(!ctx.probe.advance(ctx.state.attempt, ctx.values, false), 'Ordinary credit before recipe')
    if (!ctx.state.attempt.inputStocked) return
    ctx.require(ctx.io.cellCount(ctx.state.drive, 0, ctx.state.keys.dust) === 0, 'Ordinary item debit missing')
    ctx.require(ctx.io.cellCount(ctx.state.drive, 1, ctx.state.keys.oxygen) === 0, 'Ordinary fluid debit missing')
    ctx.marker('ORDINARY_STOCK_FROM_ME ' + ctx.io.batch().inputMarker)
    // No cell removal, output setup, or storage capacity manipulation in this batch.
    ctx.machine.getRecipeLogic().setWorkingEnabled(true)
    ctx.next('ordinary_craft')
  }

  global.oddEvFactoryPhases = global.oddEvFactoryPhases || {}
  Object.assign(global.oddEvFactoryPhases, {ordinary_baseline: ordinaryBaseline, ordinary_stock: ordinaryStock})
})()
