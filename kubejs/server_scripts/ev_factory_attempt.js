// Attempt is scoped to the same controller and port/grid identities.
global.oddEvFactoryAttempt = (() => {
  // check_pack: recipes
  var RECIPE = 'gtceu:electric_blast_furnace/titanium_trifluoride_separation'
  // check_pack: end

  function cleanInputs(values) {
    return values.dust >= 4 && values.hydrogen >= 3000 &&
      values.stockDust === 0 && values.stockHydrogen === 0
  }

  function newAttempt(controller, connected, values) {
    if (controller.getRecipeLogic().isWorking() || !cleanInputs(values)) return null
    if (values.bufferTitanium !== 0 || values.bufferAcid !== 0) return null
    return {network: connected, controller: controller, baseline: values, inputStocked: false,
      inputConsumed: false, itemPending: false, fluidPending: false,
      itemBanked: false, fluidBanked: false, age: 0}
  }

  function sameAttempt(attempt, controller, connected) {
    return attempt.controller.equals(controller) &&
      global.oddEvFactoryPorts.samePorts(attempt.network, connected)
  }

  function expectedRecipe(logic) {
    var recipe = logic.getLastOriginRecipe()
    var id = recipe ? String(recipe.id) : ''
    return logic.isWorking() && id === RECIPE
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
