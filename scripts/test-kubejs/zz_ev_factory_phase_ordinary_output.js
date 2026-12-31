// Test-only World fixture phases; no FTB state is mutated.
(() => {
  function itemReceipt(ctx, receipt) {
    var delta = ctx.values.titanium - 1
    ctx.require(delta >= 0 && delta <= 1, 'Unexpected ordinary item delta')
    if (delta !== 1 || receipt.itemTick !== null) return
    ctx.require(ctx.io.cellCount(ctx.state.drive, 0, ctx.state.keys.titanium) === 2,
      'Ordinary item backing cell receipt missing')
    receipt.itemTick = ctx.state.age
    ctx.marker('ORDINARY_ITEM_RECEIPT delta=1 tick=' + receipt.itemTick)
  }

  function fluidReceipt(ctx, receipt) {
    var delta = ctx.values.acid - 3000
    ctx.require(delta >= 0 && delta <= 3000, 'Unexpected ordinary fluid delta')
    if (delta !== 3000 || receipt.fluidTick !== null) return
    ctx.require(ctx.io.cellCount(ctx.state.drive, 1, ctx.state.keys.acid) === 6000,
      'Ordinary fluid backing cell receipt missing')
    receipt.fluidTick = ctx.state.age
    ctx.marker('ORDINARY_FLUID_RECEIPT delta=3000 tick=' + receipt.fluidTick)
  }

  function ordinaryReceipts(ctx) {
    var receipt = ctx.state.ordinary
    itemReceipt(ctx, receipt)
    fluidReceipt(ctx, receipt)
    if (receipt.itemTick !== null && receipt.fluidTick !== null && receipt.bothTick === null) {
      receipt.bothTick = ctx.state.age
    }
  }

  function markStarted(ctx, running, receipt) {
    if (!running || !ctx.state.attempt.inputConsumed || receipt.started) return
    receipt.started = true
    ctx.marker('ORDINARY_NATIVE_INPUT_CONSUMED dust=4 hydrogen=3000')
  }

  function markFinished(ctx, receipt) {
    if (!receipt.started || ctx.machine.getRecipeLogic().isWorking() || receipt.finished) return
    receipt.finished = true
    ctx.marker('ORDINARY_NATIVE_FINISH tick=' + ctx.state.age)
  }

  function missedWitness(ctx, complete, receipt) {
    if (receipt.bothTick === null || complete || ctx.state.age - receipt.bothTick < 20) return
    throw 'ORDINARY_WITNESS_MISSED actual receipts itemTick=' + receipt.itemTick +
      ' fluidTick=' + receipt.fluidTick + ' itemPending=' + ctx.state.attempt.itemPending +
      ' fluidPending=' + ctx.state.attempt.fluidPending
  }

  function confirmWitness(ctx, receipt) {
    ctx.require(receipt.started && receipt.itemTick !== null && receipt.fluidTick !== null,
      'Ordinary witness not native')
    ctx.require(ctx.state.attempt.itemBanked && ctx.state.attempt.fluidBanked, 'Ordinary witness not banked')
    ctx.marker('ORDINARY_WITNESS item=1 fluid=3000')
    ctx.next('ordinary_once')
  }

  function ordinaryCraft(ctx) {
    if (!ctx.values) return
    var nativeRunning = ctx.recipeRunning(ctx.machine)
    var complete = ctx.probe.advance(ctx.state.attempt, ctx.values, nativeRunning)
    var receipt = ctx.state.ordinary
    markStarted(ctx, nativeRunning, receipt)
    markFinished(ctx, receipt)
    // Confirm both real mounted cells remain present for every observed tick.
    ctx.io.cellCount(ctx.state.drive, 0, ctx.state.keys.titanium)
    ctx.io.cellCount(ctx.state.drive, 1, ctx.state.keys.acid)
    ordinaryReceipts(ctx)
    missedWitness(ctx, complete, receipt)
    if (complete && receipt.finished) confirmWitness(ctx, receipt)
  }

  function ordinaryOnce(ctx) {
    if (ctx.state.age < 60) return
    ctx.require(ctx.values, 'Missing final ordinary values')
    ctx.counts({titanium: 2, acid: 6000}, 'Unexpected duplicate ordinary batch')
    ctx.require(!ctx.machine.getRecipeLogic().isWorking(), 'Unexpected duplicate ordinary batch')
    ctx.require(ctx.io.cellCount(ctx.state.drive, 0, ctx.state.keys.titanium) === 2, 'Final item total changed')
    ctx.require(ctx.io.cellCount(ctx.state.drive, 1, ctx.state.keys.acid) === 6000, 'Final fluid total changed')
    ctx.marker('ORDINARY_ONE_BATCH')
    ctx.marker('DONE')
    ctx.finish()
  }

  global.oddEvFactoryPhases = global.oddEvFactoryPhases || {}
  Object.assign(global.oddEvFactoryPhases, {ordinary_craft: ordinaryCraft, ordinary_once: ordinaryOnce})
})()
