// Read actual ME grid, native configured input stock and persisted output buffers.
global.oddEvFactoryMeasure = (() => {
  var SlotList = Java.loadClass('com.gregtechceu.gtceu.integration.ae2.slot.IConfigurableSlotList')
  var AEItemKey = Java.loadClass('appeng.api.stacks.AEItemKey')
  var AEFluidKey = Java.loadClass('appeng.api.stacks.AEFluidKey')
  var ForgeRegistries = Java.loadClass('net.minecraftforge.registries.ForgeRegistries')
  var ResourceLocation = Java.loadClass('net.minecraft.resources.ResourceLocation')
  var keys = null
  var initializationFailed = false
  function registryKey(registry, factory, id) {
    var value = registry.getValue(new ResourceLocation(id))
    if (!value || String(registry.getKey(value)) !== id) throw 'Missing native AE key registry entry ' + id
    // Pinned AE2 has a unique two-argument public overload (ItemLike/Fluid, nullable tag).
    var key = factory.of(value, null)
    if (!key || String(key.getId()) !== id) throw 'Unexpected native AE key for ' + id
    console.info('ODD_EV_FACTORY KEY_VERIFIED ' + id)
    return key
  }
  function buildKeys() {
    var result = {}, batch = global.oddEvFactoryBatch
    var entries = Object.assign({}, batch.inputs, batch.outputs)
    Object.keys(entries).forEach(name => {
      var entry = entries[name], registry = entry.fluid ? ForgeRegistries.FLUIDS : ForgeRegistries.ITEMS
      result[name] = registryKey(registry, entry.fluid ? AEFluidKey : AEItemKey, entry.keyId)
    })
    return result
  }
  function initialize() {
    if (keys) return true
    if (initializationFailed) return false
    try {
      keys = buildKeys()
      console.info('ODD_EV_FACTORY KEYS ' + global.oddEvFactoryBatch.keyMarker)
      return true
    } catch (error) {
      initializationFailed = true
      console.error('ODD_EV_FACTORY KEY_FAIL ' + error)
      return false
    }
  }
  function stockList(port) {
    var traits = port.getTraits().iterator()
    var found = null
    while (traits.hasNext()) {
      var trait = traits.next()
      if (!(trait instanceof SlotList)) continue
      if (found) return null
      found = trait
    }
    return found
  }
  function measureStock(port, key) {
    var list = stockList(port)
    if (!list) return null
    var total = 0
    for (var stockIndex = 0; stockIndex < list.getConfigurableSlots(); stockIndex++) {
      var stack = list.getConfigurableSlot(stockIndex).getStock()
      if (stack && key.equals(stack.what())) total += Number(stack.amount())
    }
    return total
  }

  function measure(connected) {
    var inventory = connected.grid.getStorageService().getInventory().getAvailableStacks()
    var ports = connected.ports
    var values = {
      dust: Number(inventory.get(keys.dust)),
      oxygen: Number(inventory.get(keys.oxygen)),
      oxide: Number(inventory.get(keys.oxide)),
      antimony: Number(inventory.get(keys.antimony)),
      sulfur: Number(inventory.get(keys.sulfur)),
      stockDust: measureStock(ports['gtceu:me_input_bus'], keys.dust),
      stockOxygen: measureStock(ports['gtceu:me_input_hatch'], keys.oxygen),
      bufferOxide: global.oddEvFactoryBuffer.measure(ports['gtceu:me_output_bus'], keys.oxide),
      bufferAntimony: global.oddEvFactoryBuffer.measure(ports['gtceu:me_output_bus'], keys.antimony),
      bufferSulfur: global.oddEvFactoryBuffer.measure(ports['gtceu:me_output_hatch'], keys.sulfur),
    }
    if (Object.values(values).some(value => value === null || !Number.isSafeInteger(value) || value < 0)) return null
    return validBuffers(ports, values) ? values : null
  }
  function validBuffers(ports, values) {
    var itemCount = Number(values.bufferOxide > 0) + Number(values.bufferAntimony > 0)
    return global.oddEvFactoryBuffer.matching(ports['gtceu:me_output_bus'], itemCount) &&
      global.oddEvFactoryBuffer.matching(ports['gtceu:me_output_hatch'], Number(values.bufferSulfur > 0))
  }
  return {initialize: initialize, measure: measure}
})()
