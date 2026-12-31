// Test-only World fixture phases; no FTB state is mutated.
(() => {
  function ordinaryReceipts(ctx) {
    var receipt = ctx.state.ordinary
    var itemDelta = ctx.values.titanium - 1
    var fluidDelta = ctx.values.acid - 3000
    ctx.require(itemDelta >= 0 && itemDelta <= 1 && fluidDelta >= 0 && fluidDelta <= 3000,
      'Unexpected ordinary batch storage delta')
    if (itemDelta === 1 && receipt.itemTick === null) {
      ctx.require(ctx.io.cellCount(ctx.state.drive, 0, ctx.state.keys.titanium) === 2,
        'Ordinary item backing cell receipt missing')
      receipt.itemTick = ctx.state.age
      ctx.marker('ORDINARY_ITEM_RECEIPT delta=1 tick=' + receipt.itemTick)
    }
    if (fluidDelta === 3000 && receipt.fluidTick === null) {
      ctx.require(ctx.io.cellCount(ctx.state.drive, 1, ctx.state.keys.acid) === 6000,
        'Ordinary fluid backing cell receipt missing')
      receipt.fluidTick = ctx.state.age
      ctx.marker('ORDINARY_FLUID_RECEIPT delta=3000 tick=' + receipt.fluidTick)
    }
    if (receipt.itemTick !== null && receipt.fluidTick !== null && receipt.bothTick === null) {
      receipt.bothTick = ctx.state.age
    }
  }

  function ordinaryCraft(ctx) {
    if (!ctx.values) return
    var nativeRunning = ctx.recipeRunning(ctx.machine)
    var complete = ctx.probe.advance(ctx.state.attempt, ctx.values, nativeRunning)
    if (nativeRunning && ctx.state.attempt.inputConsumed && !ctx.state.ordinary.started) {
      ctx.state.ordinary.started = true
      ctx.marker('ORDINARY_NATIVE_INPUT_CONSUMED dust=4 hydrogen=3000')
    }
    var receipt = ctx.state.ordinary
    if (receipt.started && !ctx.machine.getRecipeLogic().isWorking() && !receipt.finished) {
      receipt.finished = true
      ctx.marker('ORDINARY_NATIVE_FINISH tick=' + ctx.state.age)
    }
    // Confirm both real mounted cells remain present for every observed tick.
    ctx.io.cellCount(ctx.state.drive, 0, ctx.state.keys.titanium)
    ctx.io.cellCount(ctx.state.drive, 1, ctx.state.keys.acid)
    ordinaryReceipts(ctx)
    if (receipt.bothTick !== null && !complete && ctx.state.age - receipt.bothTick >= 20) {
      throw 'ORDINARY_WITNESS_MISSED actual receipts itemTick=' + receipt.itemTick +
        ' fluidTick=' + receipt.fluidTick + ' itemPending=' + ctx.state.attempt.itemPending +
        ' fluidPending=' + ctx.state.attempt.fluidPending
    }
    if (!complete || !receipt.finished) return
    ctx.require(receipt.started && receipt.itemTick !== null && receipt.fluidTick !== null &&
      ctx.state.attempt.itemBanked && ctx.state.attempt.fluidBanked, 'Ordinary witness not native')
    ctx.marker('ORDINARY_WITNESS item=1 fluid=3000')
    ctx.next('ordinary_once')
  }

  function ordinaryOnce(ctx) {
    if (ctx.state.age < 60) return
    ctx.require(ctx.values && ctx.values.titanium === 2 && ctx.values.acid === 6000 &&
      !ctx.machine.getRecipeLogic().isWorking(), 'Unexpected duplicate ordinary batch')
    ctx.require(ctx.io.cellCount(ctx.state.drive, 0, ctx.state.keys.titanium) === 2 &&
      ctx.io.cellCount(ctx.state.drive, 1, ctx.state.keys.acid) === 6000, 'Final actual cell totals changed')
    ctx.marker('ORDINARY_ONE_BATCH')
    ctx.marker('DONE')
    ctx.finish()
  }

  global.oddEvFactoryPhases = global.oddEvFactoryPhases || {}
  Object.assign(global.oddEvFactoryPhases, {ordinary_craft: ordinaryCraft, ordinary_once: ordinaryOnce})
})()
