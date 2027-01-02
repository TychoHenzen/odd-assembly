// Test-only native Ender crafting helpers. No fixture runs until its console command.
global.oddIvNative = (() => {
  var lower = 'ae2:cell_component_64k', substrate = 'odd:iv_storage_substrate'
  var finalItem = 'ae2:cell_component_256k', recipeId = 'odd:ender_crafter/cell_component_256k'
  var grid = [null, lower, null, lower, substrate, lower, null, null, null]
  var sites = [[8, 200, 8], [8, 212, 8], [8, 224, 8]]
  function craft() { return global.oddEvCraft }
  function need(ok, message) { craft().require(ok, message) }
  function call(object, names, args) { return craft().call(object, names, args) }
  function id(stack) { return craft().id(stack) }
  function count(stack) { return craft().count(stack) }
  function empty(stack) { return craft().empty(stack) }
  function stackIs(stack, item) {
    if (item === null) return empty(stack)
    return !empty(stack) && id(stack) === item && count(stack) === 1
  }
  function recipeName(recipe) { return String(call(recipe, ['getId', 'm_6423_'], [])) }
  function serverTick(server) { return +call(server, ['getTickCount', 'm_129921_'], []) }
  function position(at) {
    var Pos = Java.loadClass('net.minecraft.core.BlockPos')
    return new Pos(at[0], at[1], at[2])
  }
  function guardBox(level, center) {
    for (var x = center[0] - 3; x <= center[0] + 3; x++) {
      for (var y = center[1] - 3; y <= center[1] + 3; y++) {
        for (var z = center[2] - 3; z <= center[2] + 3; z++) {
          need(String(level.getBlock(x, y, z).id) === 'minecraft:air', `Occupied IV fixture ${x} ${y} ${z}`)
        }
      }
    }
  }
  function preflight(server) {
    need(server.runCommandSilent('odd_test_origin') > 0, 'IV fixture requires actual starter chunk 0,0')
    for (var i = 0; i < sites.length; i++) guardBox(server.overworld(), sites[i])
  }
  function put(server, at, block) {
    var result = server.runCommandSilent('setblock ' + at.join(' ') + ' ' + block)
    need(result > 0, `Cannot place IV fixture ${at.join(' ')} ${block}`)
    var placed = String(server.overworld().getBlock(at[0], at[1], at[2]).id)
    need(placed === block.split('[')[0], `IV fixture block mismatch ${at.join(' ')}`)
  }
  function tile(server, at) {
    var placed = call(server.overworld(), ['getBlockEntity', 'm_7702_'], [position(at)])
    need(placed !== null, `Missing native IV tile ${at.join(' ')}`)
    return placed
  }
  function adjacent(at, x, y) { return [at[0] + x, at[1] + y, at[2]] }
  function make(server, mode, auto) {
    var at = sites[mode], block = auto ? 'extendedcrafting:auto_ender_crafter' : 'extendedcrafting:ender_crafter'
    put(server, at, block)
    if (mode !== 0) put(server, adjacent(at, 1, 0), 'extendedcrafting:ender_alternator[facing=west]')
    var machine = tile(server, at), handler = machine.getInventory()
    need(handler.getSlots() === 10 && machine.getProgress() === 0, 'IV crafter was not fresh')
    return { at: at, tile: machine, handler: handler }
  }
  function gridMatches(handler) {
    for (var i = 0; i < 9; i++) if (!stackIs(handler.getStackInSlot(i), grid[i])) return false
    return true
  }
  function gridEmpty(handler) {
    for (var i = 0; i < 9; i++) if (!empty(handler.getStackInSlot(i))) return false
    return true
  }
  function outputEmpty(handler) { return empty(handler.getStackInSlot(9)) }
  function fill(handler) {
    need(gridEmpty(handler) && outputEmpty(handler), 'IV fixture grid not empty')
    for (var i = 0; i < 9; i++) if (grid[i] !== null) handler.setStackInSlot(i, Item.of(grid[i]))
    need(gridMatches(handler), 'Actual IV craft grid does not match expected input')
  }
  function validRecipe(machine) {
    var active = machine.tile.getActiveRecipe()
    need(active !== null && recipeName(active) === recipeId, 'Live grid does not match actual IV Ender recipe')
    need(active.getCraftingTime() === 60, 'Live IV recipe time changed')
  }
  function extractOutput(handler) {
    need(gridEmpty(handler), 'IV native recipe did not consume all four real stacks')
    need(stackIs(handler.getStackInSlot(9), finalItem), 'IV native output was not exactly one 256k component')
    var output = handler.extractItem(9, 1, false)
    need(stackIs(output, finalItem) && outputEmpty(handler), 'Actual IV native output extraction failed')
  }
  return {need: need, call: call, id: id, count: count, empty: empty, stackIs: stackIs, serverTick: serverTick,
    preflight: preflight, put: put, tile: tile, adjacent: adjacent, make: make,
    gridMatches: gridMatches, gridEmpty: gridEmpty, outputEmpty: outputEmpty, fill: fill, validRecipe: validRecipe,
    extractOutput: extractOutput, grid: grid, lower: lower, substrate: substrate}
})()
