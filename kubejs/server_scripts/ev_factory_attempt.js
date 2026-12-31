// Attempt is scoped to the same controller and port/grid identities.
global.oddEvFactoryAttempt = (() => {
  var RECIPE = 'gtceu:electric_blast_furnace/titanium_trifluoride_separation'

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
    return logic.isWorking() && recipe && String(recipe.id) === RECIPE
  }

  function continueAttempt(attempt, controller, connected, values) {
    if (!attempt || !sameAttempt(attempt, controller, connected)) return newAttempt(controller, connected, values)
    var logic = controller.getRecipeLogic()
    var running = expectedRecipe(logic)
    if (++attempt.age > 2400 || (logic.isWorking() && !running)) return null
    attempt.completed = global.oddEvFactoryProof.advance(attempt, values, running)
    return attempt.invalid ? null : attempt
  }

  return {continueAttempt: continueAttempt}
})()
