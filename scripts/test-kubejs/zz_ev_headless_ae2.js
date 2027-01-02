// Fixture-only native AE2 storage and condenser acceptance, no player or quest writes.
global.oddEvHeadlessAE2 = (() => {
  var state = null
  function need(ok, message) { global.oddEvFactorySite.require(ok, message) }
  function block(server, x, id) {
    var level = server.overworld(), pos = new (Java.loadClass('net.minecraft.core.BlockPos'))(x, 230, 2)
    need(String(level.getBlock(x, 230, 2).id) === 'minecraft:air', 'AE2 fixture site occupied')
    need(server.runCommandSilent('setblock ' + x + ' 230 2 ' + id) > 0, 'AE2 fixture placement failed')
    need(String(level.getBlock(x, 230, 2).id) === id, 'AE2 fixture block mismatch')
    var value = level.getBlockEntity(pos)
    need(value, 'AE2 fixture block entity absent')
    return value
  }
  function empty(stack) { return global.oddEvCraft.empty(stack) }
  function stack(id, count) {
    var value = Item.of(id, count)
    need(!empty(value) && global.oddEvCraft.id(value) === id, 'AE2 fixture registry mismatch')
    return value
  }
  function prepare(server, x, size, modeName) {
    var condenser = block(server, x, 'ae2:condenser')
    var setting = Java.loadClass('appeng.api.config.Settings').CONDENSER_OUTPUT
    var mode = Java.loadClass('appeng.api.config.CondenserOutput')[modeName]
    need(empty(condenser.getInternalInventory().insertItem(2, stack('ae2:cell_component_' + size, 1), false)),
      'Native condenser component installation failed')
    condenser.getConfigManager().putSetting(setting, mode)
    need(condenser.getConfigManager().getSetting(setting).equals(mode), 'Native condenser mode mismatch')
    need(Number(condenser.getStoredPower()) === 0 && empty(output(condenser)), 'Condenser fixture not empty')
    return condenser
  }
  function output(condenser) { return condenser.getInternalInventory().getStackInSlot(1) }
  function feed(condenser, count) {
    need(empty(condenser.getExternalInv().insertItem(0, stack('minecraft:cobblestone', count), false)),
      'Native condenser rejected fixture cobblestone')
  }
  function threshold(condenser, expected) {
    need(Number(condenser.getRequiredPower()) === expected, 'Native condenser threshold mismatch')
  }
  function start(server) {
    need(!state, 'AE2 native probe already active')
    var drive = block(server, 2, 'ae2:drive')
    need(String(server.overworld().getBlock(2, 230, 3).id) === 'minecraft:air', 'AE2 power fixture occupied')
    need(server.runCommandSilent('setblock 2 230 3 ae2:creative_energy_cell') > 0, 'AE2 power fixture failed')
    var small = prepare(server, 4, '16k', 'SINGULARITY'), large = prepare(server, 6, '64k', 'SINGULARITY')
    var matter = prepare(server, 8, '64k', 'MATTER_BALLS')
    need(Number(small.getStorage()) < 256000 && Number(large.getStorage()) >= 256000, 'Native storage limit mismatch')
    threshold(small, 256000); threshold(large, 256000); threshold(matter, 256)
    state = {small: small, large: large, matter: matter, fed: 0, done: false, drive: drive, age: 0, cell: false}
  }
  function verifyResult(condenser, id) {
    var result = condenser.getExternalInv().extractItem(1, 1, false)
    need(!empty(result) && global.oddEvCraft.id(result) === id, 'Native condenser output mismatch ' + id)
    need(empty(output(condenser)) && Number(condenser.getStoredPower()) === 0, 'Unexpected additional condenser output')
  }
  function finish() {
    need(empty(output(state.small)), '16k condenser produced singularity')
    need(Number(state.small.getStoredPower()) === Number(state.small.getStorage()), '16k capacity not reached')
    need(empty(output(state.large)) && Number(state.large.getStoredPower()) === 255999,
      'Singularity early or missing input')
    console.info('ODD_EV_HEADLESS CONDENSER_16K_NEGATIVE CONDENSER_255999_NEGATIVE')
    feed(state.large, 1); verifyResult(state.large, 'ae2:singularity')
    console.info('ODD_EV_HEADLESS CONDENSER_256000_SINGULARITY')
    for (var matterIndex = 0; matterIndex < 4; matterIndex++) feed(state.matter, 64)
    verifyResult(state.matter, 'ae2:matter_ball')
    console.info('ODD_EV_HEADLESS CONDENSER_MATTER_BALL_MODE')
    state.done = true
  }
  function storageReady() {
    if (state.cell) return true
    var node = state.drive.getMainNode().getNode()
    if (!node || !node.isActive()) return false
    global.oddEvHeadlessCell.verify(state.drive); state.cell = true; return true
  }
  function tick() {
    if (!state || state.done) return
    need(++state.age <= 600, '64k native storage/condenser timed out')
    if (!storageReady()) return
    fillBatch()
    if (state.fed === 255999) finish()
  }
  function fillBatch() {
    // At most 64 normal-size insertions into each block per server tick; no power setters.
    for (var batchIndex = 0; batchIndex < 64 && state.fed < 255999; batchIndex++) {
      var amount = Math.min(64, 255999 - state.fed)
      feed(state.small, amount); feed(state.large, amount); state.fed += amount
    }
  }
  return {start: start, tick: tick, done: () => state && state.done}
})()
