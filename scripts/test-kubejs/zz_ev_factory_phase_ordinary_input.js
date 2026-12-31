// Test-only World fixture phases; no FTB state is mutated.
(() => {
  function ordinaryBaseline(ctx) {
    if (!ctx.values || ctx.values.dust !== 4 || ctx.values.hydrogen !== 3000) return
    ctx.require(ctx.values.titanium === 1 && ctx.values.acid === 3000 &&
      ctx.values.stockDust === 0 && ctx.values.stockHydrogen === 0 &&
      ctx.values.bufferTitanium === 0 && ctx.values.bufferAcid === 0,
    'Connected-cell ordinary baseline changed')
    ctx.require(ctx.io.cellCount(ctx.state.drive, 0, ctx.state.keys.dust) === 4 &&
      ctx.io.cellCount(ctx.state.drive, 1, ctx.state.keys.hydrogen) === 3000,
    'Ordinary inputs missing in connected cells')
    ctx.state.attempt = {baseline: ctx.values}
    ctx.state.ordinary = {itemTick: null, fluidTick: null, bothTick: null, started: false, finished: false}
    ctx.io.stockTargets(ctx.connection, ctx.state.keys, 4, 3000)
    ctx.next('ordinary_stock')
  }

  function ordinaryStock(ctx) {
    if (!ctx.values) return
    ctx.require(!ctx.probe.advance(ctx.state.attempt, ctx.values, false), 'Ordinary credit before recipe')
    if (!ctx.state.attempt.inputStocked) return
    ctx.require(ctx.io.cellCount(ctx.state.drive, 0, ctx.state.keys.dust) === 0 &&
      ctx.io.cellCount(ctx.state.drive, 1, ctx.state.keys.hydrogen) === 0, 'Ordinary native debit missing')
    ctx.marker('ORDINARY_STOCK_FROM_ME dust=4 hydrogen=3000')
    // No cell removal, output setup, or storage capacity manipulation in this batch.
    ctx.machine.getRecipeLogic().setWorkingEnabled(true)
    ctx.next('ordinary_craft')
  }

  global.oddEvFactoryPhases = global.oddEvFactoryPhases || {}
  Object.assign(global.oddEvFactoryPhases, {ordinary_baseline: ordinaryBaseline, ordinary_stock: ordinaryStock})
})()
