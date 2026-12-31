// Read actual ME grid, native configured input stock and persisted output buffers.
global.oddEvFactoryMeasure = (() => {
  var SlotList = Java.loadClass('com.gregtechceu.gtceu.integration.ae2.slot.IConfigurableSlotList')
  var KeyStorage = Java.loadClass('com.gregtechceu.gtceu.integration.ae2.utils.KeyStorage')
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
    return {
      dust: registryKey(ForgeRegistries.ITEMS, AEItemKey, 'gtceu:titanium_trifluoride_dust'),
      hydrogen: registryKey(ForgeRegistries.FLUIDS, AEFluidKey, 'gtceu:hydrogen'),
      titanium: registryKey(ForgeRegistries.ITEMS, AEItemKey, 'gtceu:hot_titanium_ingot'),
      acid: registryKey(ForgeRegistries.FLUIDS, AEFluidKey, 'gtceu:hydrofluoric_acid'),
    }
  }
  function initialize() {
    if (keys) return true
    if (initializationFailed) return false
    try {
      keys = buildKeys()
      console.info('ODD_EV_FACTORY KEYS dust hydrogen hot_titanium hydrofluoric_acid')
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

  // Read only via pinned LDLib managed fields. Never mutate the buffer or storage.
  function bufferRef(port) {
    var fields = port.getHolder().getRootStorage().getPersistedFields()
    var result = null
    var found = false
    for (var fieldIndex = 0; fieldIndex < fields.length; fieldIndex++) {
      var field = fields[fieldIndex]
      if (String(field.getKey().getName()) !== 'internalBuffer') continue
      if (found) return null
      found = true
      result = field.readRaw()
    }
    return result
  }
  function measureBuffer(port, key) {
    var buffer = bufferRef(port)
    return buffer instanceof KeyStorage ? Number(buffer.storage.getLong(key)) : null
  }
  function measure(connected) {
    var inventory = connected.grid.getStorageService().getInventory().getAvailableStacks()
    var ports = connected.ports
    var values = {
      dust: Number(inventory.get(keys.dust)),
      hydrogen: Number(inventory.get(keys.hydrogen)),
      titanium: Number(inventory.get(keys.titanium)),
      acid: Number(inventory.get(keys.acid)),
      stockDust: measureStock(ports['gtceu:me_input_bus'], keys.dust),
      stockHydrogen: measureStock(ports['gtceu:me_input_hatch'], keys.hydrogen),
      bufferTitanium: measureBuffer(ports['gtceu:me_output_bus'], keys.titanium),
      bufferAcid: measureBuffer(ports['gtceu:me_output_hatch'], keys.acid),
    }
    return Object.values(values).some(value => value === null || !Number.isSafeInteger(value)) ? null : values
  }
  return {initialize: initialize, measure: measure}
})()
