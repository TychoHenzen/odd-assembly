// Discover only an owned furnace encountered during normal player interaction.
global.oddEvFactoryOwner = (() => {
  var TeamData = Java.loadClass('dev.ftb.mods.ftbquests.quest.TeamData')
  var FakePlayer = Java.loadClass('net.minecraftforge.common.util.FakePlayer')
  var MetaMachine = Java.loadClass('com.gregtechceu.gtceu.api.machine.MetaMachine')
  var Controller = Java.loadClass('com.gregtechceu.gtceu.api.machine.feature.multiblock.IMultiController')
  var Part = Java.loadClass('com.gregtechceu.gtceu.api.machine.feature.multiblock.IMultiPart')
  var EBF = 'gtceu:electric_blast_furnace'

  function factory(machine) {
    return machine instanceof Controller && String(machine.getDefinition().getId()) === EBF
  }

  function machineController(machine) {
    if (machine instanceof Controller) return machine
    if (!(machine instanceof Part)) return null
    var choices = machine.getControllers().iterator()
    while (choices.hasNext()) {
      var candidate = choices.next().self()
      if (factory(candidate)) return candidate
    }
    return null
  }

  function uuid(player) {
    return player.getClass().getMethod('m_20148_', []).invoke(player, [])
  }

  function onlineOwner(server, owner) {
    var players = server.players
    for (var playerIndex = 0; playerIndex < players.size(); playerIndex++) {
      var player = players.get(playerIndex)
      if (owner.equals(uuid(player))) return player
    }
    return null
  }

  function realSurvival(player) {
    return player && !(player instanceof FakePlayer) && !player.isCreative() && !player.isSpectator()
  }

  function teamOf(player) {
    if (!realSurvival(player)) return null
    var data = TeamData.get(player)
    return data ? String(data.getTeamId()) : null
  }

  function discovery(level, pos, player) {
    var team = teamOf(player)
    if (!team || !level.hasChunkAt(pos)) return null
    var controller = machineController(MetaMachine.getMachine(level, pos))
    if (!factory(controller)) return null
    var owner = ownedBy(controller, player)
    if (!owner) return null
    return {team: team, machine: {level: level, pos: controller.getPos(), owner: owner, attempt: null}}
  }

  function ownedBy(controller, player) {
    var owner = controller.getOwnerUUID()
    return owner && owner.equals(uuid(player)) ? owner : null
  }

  function available(server, team, machine) {
    return teamOf(onlineOwner(server, machine.owner)) === team && machine.level.hasChunkAt(machine.pos)
  }

  function ownedController(machine) {
    var controller = MetaMachine.getMachine(machine.level, machine.pos)
    if (factory(controller) && machine.owner.equals(controller.getOwnerUUID())) return controller
    return null
  }
  return {discovery: discovery, available: available, ownedController: ownedController}
})()
