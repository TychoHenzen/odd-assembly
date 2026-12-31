// Test-only: real Elite Table output slot and input consumption, never /give.
// This helper is called only by the explicit hosted World canary command.
global.oddEvCraft = (() => {
  function require(ok, message) { if (!ok) { throw message } }
  function call(object, names, args) {
    if (typeof object[names[0]] === 'function') {
      return object[names[0]].apply(object, args)
    }
    require(typeof object[names[1]] === 'function', `Missing API ${names[1]}`)
    return object[names[1]].apply(object, args)
  }
  function id(stack) {
    const registry = Java.loadClass(
      'net.minecraftforge.registries.ForgeRegistries')
    const item = call(stack, ['getItem', 'm_41720_'], [])
    return String(registry.ITEMS.getKey(item))
  }
  function empty(stack) { return call(stack, ['isEmpty', 'm_41619_'], []) }
  function count(stack) { return call(stack, ['getCount', 'm_41613_'], []) }
  function inventory(player) {
    return call(player, ['getInventory', 'm_150109_'], [])
  }
  function actualStack(player, target) {
    var playerInv = inventory(player), found = null
    for (var slotIndex = 0; slotIndex < 36; ++slotIndex) {
      var seen = call(playerInv, ['getItem', 'm_8020_'], [slotIndex])
      if (!empty(seen) && id(seen) === target) {
        require(found === null && count(seen) === 1, `Duplicate ${target}`)
        found = seen
      }
    }
    return found
  }
  function outputSlot(menu) {
    const slot = call(menu, ['getSlot', 'm_38853_'], [0])
    return call(slot, ['getItem', 'm_7993_'], [])
  }
  function recipeFor(recipes, target) {
    const name = target.split(':')[1]
    const recipeId = `odd:extended_crafting/ev_${name}`
    const hit = recipes.find(entry => { return entry.id === recipeId })
    require(hit && hit.type === 'extendedcrafting:shaped_table', recipeId)
    const data = hit.json
    require(data.tier === 3 && data.pattern.length === 7, `Not Elite: ${name}`)
    require(data.result.item === target && data.result.count === 1, target)
    return data
  }
  function ingredientItem(ingredient, tags) {
    if (ingredient.item) return ingredient.item
    const circuit = 'gtceu:micro_processor_computer'
    require(tags[ingredient.tag].indexOf(circuit) >= 0, 'Invalid EV tag')
    return circuit
  }
  function inputs(data, tags) {
    var items = []
    for (var rowIndex = 0; rowIndex < data.pattern.length; ++rowIndex) {
      var recipeRow = data.pattern[rowIndex]
      require(recipeRow.length === 7, 'Not a 7x7 table row')
      for (var colIndex = 0; colIndex < recipeRow.length; ++colIndex) {
        var entry = data.key[recipeRow[colIndex]]
        items.push(ingredientItem(entry, tags));
      }
    }
    require(items.length === 49, 'Not 49 occupied table slots');
    return items
  }
  function craft(server, player, spec) {
    const at = spec.at, target = spec.target, tags = spec.tags
    const level = server.overworld(), coords = `${at.x} ${at.y} ${at.z}`
    const data = recipeFor(spec.recipes, target), items = inputs(data, tags)
    require(actualStack(player, target) === null, 'Controller already held')
    const before = call(level, ['getBlockState', 'm_8055_'], [at])
    require(call(before, ['isAir', 'm_60795_'], []), 'Table site occupied')
    server.runCommandSilent(`setblock ${coords} extendedcrafting:elite_table`)
    const tile = call(level, ['getBlockEntity', 'm_7702_'], [at])
    const handler = tile.getInventory()
    require(handler.getSlots() === 49, 'Not an Elite table inventory')
    for (let i = 0; i < 48; ++i) handler.setStackInSlot(i, Item.of(items[i]))
    const ctx = { level: level, player: player, at: at, target: target,
      handler: handler, items: items }
    const diag = global.oddEvDiagnostic
    require(empty(outputSlot(diag.menu(ctx, 48))), 'Missing cell still crafts')
    handler.setStackInSlot(48, Item.of(items[48]))
    const menu = diag.menu(ctx, 49)
    const available = outputSlot(menu)
    require(!empty(available) && id(available) === target, 'Wrong table result')
    require(count(available) === 1, 'Wrong table result count')
    call(menu, ['quickMoveStack', 'm_7648_'], [player, 0])
    const actual = actualStack(player, target)
    require(actual !== null && empty(outputSlot(menu)), 'Output not taken')
    for (let i = 0; i < 49; ++i) {
      require(empty(handler.getStackInSlot(i)), `Unconsumed input ${i}`)
    }
    console.info(`ODD_EV_CONTROLLERS CRAFTED ${target} consumed49`)
    return actual
  }
  return { require: require, call: call, id: id, empty: empty,
    count: count, inventory: inventory, actualStack: actualStack, craft: craft }
})()
