// Test-only APIs: actual native cell inventory and configured stock, never direct stock writes.
global.oddEvFactoryFixtureIO = (() => {
  const AEItemKey = Java.loadClass('appeng.api.stacks.AEItemKey')
  const AEFluidKey = Java.loadClass('appeng.api.stacks.AEFluidKey')
  const Stack = Java.loadClass('appeng.api.stacks.GenericStack')
  const Items = Java.loadClass('net.minecraftforge.registries.ForgeRegistries')
  const Resource = Java.loadClass('net.minecraft.resources.ResourceLocation')
  const SlotList = Java.loadClass('com.gregtechceu.gtceu.integration.ae2.slot.IConfigurableSlotList')
  const Energy = Java.loadClass('com.gregtechceu.gtceu.api.capability.IEnergyContainer')
  const Direction = Java.loadClass('net.minecraft.core.Direction')
  const Mode = Java.loadClass('appeng.api.config.Actionable')
  const Source = Java.loadClass('appeng.api.networking.security.IActionSource')
  function require(ok, message) { global.oddEvFactorySite.require(ok, message) }
  function item(id) {
    var stack = Item.of(id, 1)
    require(!global.oddEvCraft.empty(stack), 'Fixture item empty ' + id)
    require(global.oddEvCraft.id(stack) === id, 'Fixture item registry mismatch ' + id)
    return stack
  }
  function key(registry, factory, id) {
    var value = registry.getValue(new Resource(id))
    require(value && String(registry.getKey(value)) === id, 'Fixture registry mismatch ' + id)
    var actual = factory.of(value, null)
    require(actual && String(actual.getId()) === id, 'Fixture AE key mismatch ' + id)
    return actual
  }
  function keys() {
    return {
      dust: key(Items.ITEMS, AEItemKey, 'gtceu:titanium_trifluoride_dust'),
      hydrogen: key(Items.FLUIDS, AEFluidKey, 'gtceu:hydrogen'),
      titanium: key(Items.ITEMS, AEItemKey, 'gtceu:hot_titanium_ingot'),
      acid: key(Items.FLUIDS, AEFluidKey, 'gtceu:hydrofluoric_acid'),
    }
  }
  function configure(port, stack) {
    var traits = port.getTraits().iterator()
    var found = null
    while (traits.hasNext()) {
      var candidate = traits.next()
      if (!(candidate instanceof SlotList)) continue
      require(found === null, 'Duplicate configurable slot list')
      found = candidate
    }
    require(found !== null, 'Configurable slot list absent')
    found.getConfigurableSlot(0).setConfig(stack)
  }
  function stockTargets(connection, keys, amounts) {
    configure(connection.ports['gtceu:me_input_bus'],
      amounts[0] ? new Stack(keys.dust, amounts[0]) : null)
    configure(connection.ports['gtceu:me_input_hatch'],
      amounts[1] ? new Stack(keys.hydrogen, amounts[1]) : null)
  }
  function supplyPower(server) {
    var machine = global.oddEvFactorySite.energyHatch(server)
    require(machine !== null, 'Missing energy hatch')
    var traits = machine.getTraits().iterator()
    var container = null
    while (traits.hasNext()) {
      var trait = traits.next()
      if (trait instanceof Energy) container = trait
    }
    require(container !== null && container.inputsEnergy(Direction.EAST), 'Native HV energy input absent')
    // Test-only power source injects one normal HV packet through the hatch.
    container.acceptEnergyFromNetwork(Direction.EAST, 512, 1)
  }
  function storage(connection) { return connection.grid.getStorageService().getInventory() }
  function insert(connection, key, amount) {
    require(Number(storage(connection).insert(key, amount, Mode.MODULATE, Source.empty())) === amount,
      'Actual ME storage insertion failed')
  }
  function extract(connection, key, amount) {
    require(Number(storage(connection).extract(key, amount, Mode.MODULATE, Source.empty())) === amount,
      'Actual ME storage extraction failed')
  }
  function install(drive, stacks) {
    var inventory = drive.getInternalInventory()
    for (var slotIndex = 0; slotIndex < stacks.length; slotIndex++) {
      var remainder = inventory.insertItem(slotIndex, stacks[slotIndex], false)
      require(global.oddEvCraft.empty(remainder), 'Native drive refused storage cell')
    }
  }
  function remove(drive) {
    var inventory = drive.getInternalInventory()
    var removed = []
    for (var removeIndex = 0; removeIndex < 2; removeIndex++) {
      var cell = inventory.extractItem(removeIndex, 1, false)
      require(!global.oddEvCraft.empty(cell), 'Native drive cell removal failed')
      removed.push(cell)
    }
    return removed
  }
  function cellCount(drive, slot, key) {
    var cell = drive.getCellInventory(slot)
    require(cell !== null, 'Backing cell inventory missing')
    return Number(cell.getAvailableStacks().get(key))
  }
  return {keys: keys, stockTargets: stockTargets, supplyPower: supplyPower,
    insert: insert, extract: extract, install: install, remove: remove, cellCount: cellCount,
    newCells: () => [item('ae2:item_storage_cell_1k'), item('ae2:fluid_storage_cell_1k')]}
})()
