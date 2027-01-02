// Test-only World fixture phases; each actual backing key is measured separately.
(() => {
  function outputReceipt(ctx, name, spec) {
    var receipt = ctx.state.ordinary, delta = ctx.values[name] - spec.amount
    ctx.require(delta >= 0 && delta <= spec.amount, 'Unexpected ordinary delta ' + name)
    if (delta !== spec.amount || receipt.ticks[name] !== undefined) return
    ctx.require(ctx.io.cellCount(ctx.state.drive, spec.fluid ? 1 : 0, ctx.state.keys[name]) === 2 * spec.amount,
      'Ordinary backing cell receipt missing ' + name)
    receipt.ticks[name] = ctx.state.age
    ctx.marker('ORDINARY_' + name.toUpperCase() + '_RECEIPT delta=' + spec.amount + ' tick=' + receipt.ticks[name])
  }
  function ordinaryReceipts(ctx) {
    var receipt = ctx.state.ordinary
    ctx.io.eachOutput((name, spec) => outputReceipt(ctx, name, spec))
    if (Object.keys(receipt.ticks).length === Object.keys(ctx.io.batch().outputs).length && receipt.allTick === null) {
      receipt.allTick = ctx.state.age
    }
  }
  function markStarted(ctx, running, receipt) {
    if (!running || !ctx.state.attempt.inputConsumed || receipt.started) return
    receipt.started = true
    ctx.marker('ORDINARY_NATIVE_INPUT_CONSUMED ' + ctx.io.batch().inputMarker)
  }
  function markFinished(ctx, receipt) {
    if (!receipt.started || ctx.machine.getRecipeLogic().isWorking() || receipt.finished) return
    receipt.finished = true
    ctx.marker('ORDINARY_NATIVE_FINISH tick=' + ctx.state.age)
  }
  function missedWitness(ctx, complete, receipt) {
    if (receipt.allTick === null || complete || ctx.state.age - receipt.allTick < 20) return
    throw 'ORDINARY_WITNESS_MISSED actual receipts=' + JSON.stringify(receipt.ticks) +
      ' native=' + JSON.stringify(ctx.state.attempt.receipts)
  }
  function confirmWitness(ctx, receipt) {
    ctx.require(receipt.started && receipt.allTick !== null, 'Ordinary witness not native')
    ctx.io.eachOutput(name => ctx.require(ctx.state.attempt.receipts[name].banked,
      'Ordinary witness not banked ' + name))
    ctx.marker('ORDINARY_WITNESS ' + ctx.io.batch().outputMarker)
    ctx.next('ordinary_once')
  }
  function ordinaryCraft(ctx) {
    if (!ctx.values) return
    var nativeRunning = ctx.recipeRunning(ctx.machine)
    var complete = ctx.probe.advance(ctx.state.attempt, ctx.values, nativeRunning)
    var receipt = ctx.state.ordinary
    markStarted(ctx, nativeRunning, receipt)
    markFinished(ctx, receipt)
    ctx.io.eachOutput((name, spec) => ctx.io.cellCount(ctx.state.drive, spec.fluid ? 1 : 0, ctx.state.keys[name]))
    ordinaryReceipts(ctx)
    missedWitness(ctx, complete, receipt)
    if (complete && receipt.finished) confirmWitness(ctx, receipt)
  }
  function ordinaryOnce(ctx) {
    if (ctx.state.age < 60) return
    ctx.require(ctx.values, 'Missing final ordinary values')
    ctx.counts(ctx.io.outputs(2), 'Unexpected duplicate ordinary batch')
    ctx.require(!ctx.machine.getRecipeLogic().isWorking(), 'Unexpected duplicate ordinary batch')
    ctx.io.checkOutputCells(ctx, 2)
    ctx.marker('ORDINARY_ONE_BATCH')
    ctx.marker('DONE')
    ctx.finish()
  }
  global.oddEvFactoryPhases = global.oddEvFactoryPhases || {}
  Object.assign(global.oddEvFactoryPhases, {ordinary_craft: ordinaryCraft, ordinary_once: ordinaryOnce})
})()
