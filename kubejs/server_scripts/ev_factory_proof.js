// Source-correlated transition only. No FTB state, machine, or storage writes.
global.oddEvFactoryProof = (() => {
  function batch() { return global.oddEvFactoryBatch }
  function every(entries, predicate) {
    return Object.keys(entries).every(name => predicate(name, entries[name]))
  }
  function emptyBuffers(values) {
    return every(batch().outputs, (name, entry) => values[entry.buffer] === 0)
  }
  function exactDebit(before, values) {
    return every(batch().inputs, (name, entry) => before[name] - values[name] === entry.amount)
  }
  function stockArrived(before, values) {
    return exactDebit(before, values) && every(batch().inputs, (name, entry) => values[entry.stock] === entry.amount)
  }
  function consumed(values, running) {
    return running && every(batch().inputs, (name, entry) => values[entry.stock] === 0)
  }
  function input(attempt, values, running) {
    if (!attempt.inputStocked && stockArrived(attempt.baseline, values)) attempt.inputStocked = true
    if (attempt.inputStocked && consumed(values, running)) attempt.inputConsumed = true
  }
  function pending(receipt, sample) {
    var buffer = sample.buffer, delta = sample.delta, expected = sample.expected
    if (buffer === 0 && delta === 0) return true
    if (buffer !== expected || delta !== 0) return false
    receipt.pending = true
    return true
  }
  function draining(receipt, sample) {
    var buffer = sample.buffer, delta = sample.delta, expected = sample.expected
    if (delta < receipt.delta || delta > expected || buffer !== expected - delta) return false
    receipt.delta = delta
    receipt.banked = delta === expected
    return true
  }
  function observeReceipt(attempt, name, values) {
    var entry = batch().outputs[name]
    var receipt = attempt.receipts[name] || {pending: false, banked: false, delta: 0}
    attempt.receipts[name] = receipt
    var sample = {delta: values[name] - attempt.baseline[name], buffer: values[entry.buffer], expected: entry.amount}
    return receipt.pending ? draining(receipt, sample) : pending(receipt, sample)
  }
  function output(attempt, values) {
    if (!attempt.receipts) attempt.receipts = {}
    if (!every(batch().outputs, name => observeReceipt(attempt, name, values))) attempt.invalid = true
  }
  function quietBeforeConsumption(attempt, values) {
    if (!emptyBuffers(values) || !every(batch().outputs, name => values[name] === attempt.baseline[name])) {
      attempt.invalid = true
    }
  }
  function advance(attempt, values, running) {
    input(attempt, values, running)
    if (attempt.invalid) return false
    if (!attempt.inputConsumed) { quietBeforeConsumption(attempt, values); return false }
    if (!exactDebit(attempt.baseline, values)) { attempt.invalid = true; return false }
    output(attempt, values)
    return !running && banked(attempt)
  }
  function banked(attempt) {
    return !attempt.invalid && every(batch().outputs, name => attempt.receipts[name].banked)
  }
  return {advance: advance, emptyBuffers: emptyBuffers}
})()
