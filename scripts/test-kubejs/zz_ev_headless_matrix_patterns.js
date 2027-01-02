// Native AE2 pattern encoding + real ExtendedAE exposed inventory filter.
global.oddEvHeadlessMatrixPatterns = (() => {
  function need(ok, message) { global.oddEvFactorySite.require(ok, message) }
  function cls(name) { return Java.loadClass(name) }
  function key(id) {
    var registry = cls('net.minecraftforge.registries.ForgeRegistries').ITEMS
    var value = registry.getValue(new (cls('net.minecraft.resources.ResourceLocation'))(id))
    var actual = cls('appeng.api.stacks.AEItemKey').of(value, null)
    need(actual && String(actual.getId()) === id, 'Matrix key mismatch ' + id)
    return actual
  }
  function call(object, named, pinned, args) {
    var method = typeof object[named] === 'function' ? named : pinned
    need(typeof object[method] === 'function', 'Missing native API ' + pinned)
    return object[method].apply(object, args)
  }
  function craftingPattern(server) {
    var manager = call(server, 'getRecipeManager', 'm_7465_', [])
    var id = new (cls('net.minecraft.resources.ResourceLocation'))('minecraft:crafting_table')
    var match = call(manager, 'byKey', 'm_44043_', [id])
    need(match.isPresent(), 'Actual native crafting table recipe missing')
    var recipe = match.get(), inItems = [], filled = [0, 1, 3, 4]
    for (var i = 0; i < 9; i++) inItems.push(Item.of(filled.indexOf(i) >= 0 ? 'minecraft:oak_planks' : 'minecraft:air'))
    return cls('appeng.api.crafting.PatternDetailsHelper').encodeCraftingPattern(
      recipe, inItems, Item.of('minecraft:crafting_table'), false, false)
  }
  function processingPattern() {
    var stack = cls('appeng.api.stacks.GenericStack')
    return cls('appeng.api.crafting.PatternDetailsHelper').encodeProcessingPattern(
      [new stack(key('minecraft:cobblestone'), 1)], [new stack(key('minecraft:stone'), 1)])
  }
  function install(server, patternTile) {
    var inv = patternTile.getExposedInventory(), unsupported = processingPattern()
    var supported = craftingPattern(server), empty = global.oddEvCraft.empty
    need(!empty(unsupported) && !empty(supported), 'Native encoded pattern creation failed')
    need(!empty(inv.insertItem(0, unsupported, false)) && empty(inv.getStackInSlot(0)), 'Matrix accepted processing')
    need(empty(inv.insertItem(0, supported, false)) && !empty(inv.getStackInSlot(0)), 'Matrix rejected crafting')
    console.info('ODD_EV_HEADLESS MATRIX_PROCESSING_REJECTED MATRIX_CRAFTING_ACCEPTED')
  }
  return {install: install, key: key}
})()
