// Source-correlated transition only. No FTB state, machine, or storage writes.
global.oddEvFactoryProof = (() => {
  function stockArrived(before, values) {
    return before.dust - values.dust === 4 && before.hydrogen - values.hydrogen === 3000 &&
      values.stockDust === 4 && values.stockHydrogen === 3000
  }

  function input(attempt, values, running) {
    if (!attempt.inputStocked && stockArrived(attempt.baseline, values)) attempt.inputStocked = true
    if (!attempt.inputStocked || !running) return
    if (values.stockDust === 0 && values.stockHydrogen === 0) attempt.inputConsumed = true
  }

  function itemOutput(attempt, values) {
    var baseline = attempt.baseline
    if (values.bufferTitanium === 1 && values.titanium === baseline.titanium) attempt.itemPending = true
    if (!attempt.itemPending || attempt.itemBanked || values.bufferTitanium !== 0) return
    attempt.itemBanked = values.titanium - baseline.titanium === 1
    if (!attempt.itemBanked) attempt.invalid = true
  }

  function fluidOutput(attempt, values) {
    var baseline = attempt.baseline
    if (values.bufferAcid === 3000 && values.acid === baseline.acid) attempt.fluidPending = true
    if (!attempt.fluidPending || attempt.fluidBanked || values.bufferAcid !== 0) return
    attempt.fluidBanked = values.acid - baseline.acid === 3000
    if (!attempt.fluidBanked) attempt.invalid = true
  }

  function finalCounts(baseline, values) {
    return values.bufferTitanium === 0 && values.bufferAcid === 0 &&
      values.titanium - baseline.titanium === 1 && values.acid - baseline.acid === 3000
  }

  function advance(attempt, values, running) {
    input(attempt, values, running)
    if (!attempt.inputConsumed || attempt.invalid) return false
    itemOutput(attempt, values)
    fluidOutput(attempt, values)
    if (attempt.invalid || !attempt.itemBanked || !attempt.fluidBanked) return false
    return finalCounts(attempt.baseline, values)
  }

  return {advance: advance}
})()
