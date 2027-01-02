// Attempt is scoped to the same controller and port/grid identities.
global.oddEvFactoryAttempt = (() => {
  function batch() { return global.oddEvFactoryBatch }

  function cleanInputs(values) {
    return values.dust >= batch().inputs.dust.amount && values.oxygen >= batch().inputs.oxygen.amount &&
      values.stockDust === 0 && values.stockOxygen === 0
  }

  function newAttempt(controller, connected, values) {
    if (controller.getRecipeLogic().isWorking() || !cleanInputs(values)) return null
    if (!global.oddEvFactoryProof.emptyBuffers(values)) return null
    return {network: connected, controller: controller, baseline: values, inputStocked: false,
      inputConsumed: false, receipts: {}, age: 0}
  }

  function sameAttempt(attempt, controller, connected) {
    return attempt.controller.equals(controller) &&
      global.oddEvFactoryPorts.samePorts(attempt.network, connected)
  }

  function expectedRecipe(logic) {
    var recipe = logic.getLastOriginRecipe()
    var id = recipe ? String(recipe.id) : ''
    return logic.isWorking() && id === batch().recipe
  }

  function expired(attempt, logic, running) {
    return ++attempt.age > 2400 || (logic.isWorking() && !running)
  }

  function continueAttempt(attempt, reading) {
    if (!attempt || !sameAttempt(attempt, reading.controller, reading.connected)) {
      return newAttempt(reading.controller, reading.connected, reading.values)
    }
    var logic = reading.controller.getRecipeLogic()
    var running = expectedRecipe(logic)
    if (expired(attempt, logic, running)) return null
    attempt.completed = global.oddEvFactoryProof.advance(attempt, reading.values, running)
    return attempt.invalid ? null : attempt
  }

  return {continueAttempt: continueAttempt}
})()
