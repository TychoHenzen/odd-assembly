// Source-correlated transition only. No FTB state, machine, or storage writes.
global.oddEvFactoryProof = (() => {
  function stockArrived(before, values) {
    return before.dust - values.dust === 4 && before.hydrogen - values.hydrogen === 3000 &&
      values.stockDust === 4 && values.stockHydrogen === 3000
  }

  function consumed(values, running) {
    return running && values.stockDust === 0 && values.stockHydrogen === 0
  }

  function input(attempt, values, running) {
    if (!attempt.inputStocked && stockArrived(attempt.baseline, values)) attempt.inputStocked = true
    if (attempt.inputStocked && consumed(values, running)) attempt.inputConsumed = true
  }

  function itemOutput(attempt, values) {
    var baseline = attempt.baseline
    if (values.bufferTitanium === 1 && values.titanium === baseline.titanium) attempt.itemPending = true
    if (itemDrained(attempt, values)) bankItem(attempt, values.titanium - baseline.titanium)
  }

  function itemDrained(attempt, values) {
    return attempt.itemPending && !attempt.itemBanked && values.bufferTitanium === 0
  }

  function bankItem(attempt, delta) {
    attempt.itemBanked = delta === 1
    if (!attempt.itemBanked) attempt.invalid = true
  }

  function fluidOutput(attempt, values) {
    var baseline = attempt.baseline
    if (values.bufferAcid === 3000 && values.acid === baseline.acid) attempt.fluidPending = true
    if (fluidDrained(attempt, values)) bankFluid(attempt, values.acid - baseline.acid)
  }

  function fluidDrained(attempt, values) {
    return attempt.fluidPending && !attempt.fluidBanked && values.bufferAcid === 0
  }

  function bankFluid(attempt, delta) {
    attempt.fluidBanked = delta === 3000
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
    return complete(attempt) && finalCounts(attempt.baseline, values)
  }

  function complete(attempt) {
    return !attempt.invalid && attempt.itemBanked && attempt.fluidBanked
  }

  return {advance: advance}
})()
