// Fixture-only setup, actual survival player places and interacts with the controller.
global.oddEvPlayerSite = (() => {
  var FakePlayer = Java.loadClass('net.minecraftforge.common.util.FakePlayer')
  var Pos = Java.loadClass('net.minecraft.core.BlockPos')
  function require(ok, message) { global.oddEvFactorySite.require(ok, message) }
  function name(player) { return String(player.name.string) }
  function uuid(player) { return player.getClass().getMethod('m_20148_', []).invoke(player, []) }
  function actualUser(player) {
    return player && !(player instanceof FakePlayer) && !player.hasPermissions(2) &&
      !player.isCreative() && !player.isSpectator()
  }
  function stand(player) {
    player.server.runCommandSilent('tp ' + name(player) + ' 8.5 238 5.5 0 0')
  }
  function support(server, z) {
    var level = server.overworld()
    require(String(level.getBlock(8, 237, z).id) === 'minecraft:air', 'Fixture support occupied')
    require(server.runCommandSilent('setblock 8 237 ' + z + ' minecraft:stone') > 0, 'Fixture support placement failed')
  }
  function setup(player) {
    var server = player.server
    server.runCommandSilent('forceload add 0 0')
    global.oddEvFactorySite.shell(server, true)
    support(server, 7)
    support(server, 5)
    server.runCommandSilent('item replace entity OddTester hotbar.0 with gtceu:electric_blast_furnace 1')
    stand(player)
    require(String(server.overworld().getBlock(8, 238, 7).id) === 'minecraft:air', 'Controller fixture occupied')
    player.sendData('odd_ev_player', {stage: 'place'})
  }
  function verifyOwner(player) {
    var machine = global.oddEvFactorySite.machine(player.server)
    if (!machine || !machine.isFormed()) return false
    var owner = machine.getOwnerUUID()
    require(owner && owner.equals(uuid(player)), 'Actual placed controller owner mismatch')
    return true
  }
  function visitor(player) {
    var machine = global.oddEvFactorySite.machine(player.server)
    require(machine && machine.isFormed(), 'Visitor has no real formed controller')
    require(machine.getOwnerUUID() && !machine.getOwnerUUID().equals(uuid(player)), 'Visitor owns controller')
    stand(player)
    player.sendData('odd_ev_player', {stage: 'interact'})
  }
  return {actualUser: actualUser, name: name, uuid: uuid, setup: setup, verifyOwner: verifyOwner, visitor: visitor}
})()
