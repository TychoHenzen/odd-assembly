// Test-only exact batch accounting, independent of physical site setup.
global.oddEvFactoryFixtureBatch = (() => {
  function batch() { return global.oddEvFactoryBatch }
  function inputAmounts() { return [batch().inputs.dust.amount, batch().inputs.oxygen.amount] }
  function outputs(multiplier, buffers) {
    var result = {}, specs = batch().outputs
    Object.keys(specs).forEach(name => {
      var spec = specs[name]
      result[buffers ? spec.buffer : name] = multiplier * spec.amount
    })
    return result
  }
  function eachOutput(action) {
    var specs = batch().outputs
    Object.keys(specs).forEach(name => action(name, specs[name]))
  }
  function checkOutputCells(ctx, multiplier) {
    eachOutput((name, spec) => {
      var count = global.oddEvFactoryFixtureIO.cellCount(ctx.state.drive, spec.fluid ? 1 : 0, ctx.state.keys[name])
      ctx.require(count === spec.amount * multiplier,
        'Actual backing cell receipt mismatch ' + name)
    })
  }
  return {batch: batch, inputAmounts: inputAmounts, outputs: outputs, eachOutput: eachOutput,
    checkOutputCells: checkOutputCells}
})()
