// Real native 64k item cell and backing-inventory capacity, not a crafted-item claim.
global.oddEvHeadlessCell = (() => {
  function need(ok, message) { global.oddEvFactorySite.require(ok, message) }
  function empty(stack) { return global.oddEvCraft.empty(stack) }
  function stack(id, count) {
    var result = Item.of(id, count)
    need(!empty(result) && global.oddEvCraft.id(result) === id, 'AE2 fixture registry mismatch')
    return result
  }
  function verify(drive) {
    var item = stack('ae2:item_storage_cell_64k', 1)
    var keyFactory = Java.loadClass('appeng.api.stacks.AEItemKey')
    var registries = Java.loadClass('net.minecraftforge.registries.ForgeRegistries')
    var resource = new (Java.loadClass('net.minecraft.resources.ResourceLocation'))('minecraft:cobblestone')
    var key = keyFactory.of(registries.ITEMS.getValue(resource), null)
    var mode = Java.loadClass('appeng.api.config.Actionable')
    var source = Java.loadClass('appeng.api.networking.security.IActionSource')
    need(key && String(key.getId()) === 'minecraft:cobblestone', 'AE2 storage key mismatch')
    need(empty(drive.getInternalInventory().insertItem(0, item, false)), '64k cell native installation failed')
    var cell = drive.getOriginalCellInventory(0)
    need(cell && Number(cell.getTotalBytes()) === 65536, 'Native 64k cell byte capacity mismatch')
    need(Number(cell.insert(key, 150000, mode.MODULATE, source.empty())) === 150000, '64k storage insert failed')
    need(Number(cell.getAvailableStacks().get(key)) === 150000, '64k backing cell count mismatch')
    need(Number(cell.extract(key, 150000, mode.MODULATE, source.empty())) === 150000, '64k storage extract failed')
    need(Number(cell.getAvailableStacks().get(key)) === 0, '64k backing cell not empty')
    console.info('ODD_EV_HEADLESS AE2_CELL_64K bytes=65536 inserted=150000 extracted=150000')
  }
  return {verify: verify}
})()
