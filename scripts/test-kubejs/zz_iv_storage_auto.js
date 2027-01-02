// Actual native Auto Ender Crafter: save and select a recipe, then move its four
// template samples into the chest above. Only native powered insertion refills it.
global.oddIvAuto = (() => {
  function native() { return global.oddIvNative }
  function chestHandler(tile) {
    var Caps = Java.loadClass('net.minecraftforge.common.capabilities.ForgeCapabilities')
    var Direction = Java.loadClass('net.minecraft.core.Direction')
    var optional = tile.getCapability(Caps.ITEM_HANDLER, Direction.DOWN)
    native().need(optional.isPresent(), 'IV input chest has no downward item handler')
    return optional.resolve().get()
  }
  function moveSamples(machine, chest) {
    var api = native(), chestSlot = 0
    for (var i = 0; i < 9; i++) {
      if (api.grid[i] === null) continue
      var stack = machine.handler.extractItem(i, 1, false)
      api.need(api.stackIs(stack, api.grid[i]), 'Could not extract real saved-pattern sample')
      api.need(api.empty(chest.insertItem(chestSlot++, stack, false)), 'Real input chest refused sample')
    }
    api.need(api.gridEmpty(machine.handler) && api.outputEmpty(machine.handler), 'Auto grid not empty before pull')
  }
  function countInputs(handler, slots) {
    var api = native(), counts = [0, 0]
    for (var i = 0; i < slots; i++) {
      var stack = handler.getStackInSlot(i)
      if (api.empty(stack)) continue
      var item = api.id(stack)
      api.need(item === api.lower || item === api.substrate, 'Unexpected auto fixture item ' + item)
      var index = item === api.lower ? 0 : 1
      counts[index] += api.count(stack)
    }
    return counts
  }
  function setup(server) {
    var api = native(), machine = api.make(server, 2, true), chestAt = api.adjacent(machine.at, 0, 1)
    api.put(server, chestAt, 'minecraft:chest')
    var chest = chestHandler(api.tile(server, chestAt))
    api.fill(machine.handler)
    api.validRecipe(machine)
    machine.tile.saveRecipe(0)
    machine.tile.selectRecipe(0)
    var storage = machine.tile.getRecipeStorage()
    api.need(storage.hasRecipe(0) && storage.getSelected() === 0, 'Native auto Ender recipe was not saved and selected')
    api.need(api.gridMatches(storage.getSelectedRecipeGrid()), 'Native saved grid does not match actual recipe')
    moveSamples(machine, chest)
    var initial = countInputs(chest, chest.getSlots())
    api.need(initial[0] === 3 && initial[1] === 1, 'Real above-chest initial contents wrong')
    api.need(machine.tile.getEnergy().getEnergyStored() === 0, 'Fresh Auto crafter already had FE')
    api.put(server, api.adjacent(machine.at, -1, 0), 'createaddition:creative_energy')
    console.info('ODD_IV_STORAGE AUTO_SAVED selected=0 above_chest=3+1 grid=empty')
    machine.chest = chest
    machine.pulled = false
    machine.powered = false
    return machine
  }
  function conserve(above, actual) {
    native().need(above[0] + actual[0] === 3 && above[1] + actual[1] === 1, 'Auto input conservation failed')
  }
  function observePull(machine, above) {
    var api = native()
    if (machine.pulled || !api.gridMatches(machine.handler)) return
    api.need(above[0] === 0 && above[1] === 0 && machine.powered, 'Auto fill did not pull real chest items using FE')
    api.validRecipe(machine)
    machine.pulled = true
    console.info('ODD_IV_STORAGE AUTO_PULLED 3+1 native_FE above_chest=empty')
  }
  function beforeCompletion(machine) {
    var above = countInputs(machine.chest, machine.chest.getSlots())
    conserve(above, countInputs(machine.handler, 9))
    machine.powered = machine.powered || machine.tile.getEnergy().getEnergyStored() > 0
    observePull(machine, above)
  }
  function completed(machine) {
    var api = native(), above = countInputs(machine.chest, machine.chest.getSlots())
    api.need(machine.pulled && machine.powered && above[0] === 0 && above[1] === 0, 'No native auto transfer proof')
  }
  return {setup: setup, beforeCompletion: beforeCompletion, completed: completed}
})()
