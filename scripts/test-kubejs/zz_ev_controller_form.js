// Test-only structure assembly from supplied materials. No granted controller.
global.oddEvFormation = (() => {
  function craft() { return global.oddEvCraft }
  function player(server) {
    const factory = Java.loadClass(
      'net.minecraftforge.common.util.FakePlayerFactory')
    const Profile = Java.loadClass('com.mojang.authlib.GameProfile')
    const UUID = Java.loadClass('java.util.UUID')
    const fake = factory.get(server.overworld(),
      new Profile(UUID.randomUUID(), 'OddE3Probe'))
    const c = craft()
    c.require(!c.call(fake, ['isCreative', 'm_7500_'], []), 'Creative player')
    c.require(!c.call(fake, ['isSpectator', 'm_5833_'], []), 'Spectator player')
    return fake
  }
  function blockId(level, pos) {
    const c = craft()
    const state = c.call(level, ['getBlockState', 'm_8055_'], [pos]);
    return `${state.getBlock().getId()}`
  }
  function place(server, fake, spec) {
    const at = spec.at, target = spec.target, actual = spec.actual
    const c = craft(), level = server.overworld()
    const Pos = Java.loadClass('net.minecraft.core.BlockPos')
    const Vec = Java.loadClass('net.minecraft.world.phys.Vec3')
    const Hit = Java.loadClass('net.minecraft.world.phys.BlockHitResult')
    const Direction = Java.loadClass('net.minecraft.core.Direction')
    const Hand = Java.loadClass('net.minecraft.world.InteractionHand')
    const Context = Java.loadClass(
      'net.minecraft.world.item.context.BlockPlaceContext')
    const below = new Pos(at.x, at.y - 1, at.z)
    const support = `${below.x} ${below.y} ${below.z}`
    c.require(blockId(level, at) === 'minecraft:air', 'Site occupied')
    c.require(blockId(level, below) === 'minecraft:air', 'Support occupied')
    server.runCommandSilent(`setblock ${support} minecraft:stone`)
    const hit = new Hit(new Vec(at.x + 0.5, at.y, at.z + 0.5),
      Direction.UP, below, false)
    const context = new Context(level, fake, Hand.MAIN_HAND, actual, hit)
    const item = c.call(actual, ['getItem', 'm_41720_'], [])
    c.call(item, ['place', 'm_40576_'], [context])
    c.require(c.empty(actual), 'Crafted controller stack not consumed')
    c.require(blockId(level, at) === target, 'Controller was not placed')
    server.runCommandSilent(`setblock ${support} minecraft:air`)
    console.info(`ODD_EV_CONTROLLERS PLACED ${target}`)
    const machineClass = Java.loadClass(
      'com.gregtechceu.gtceu.api.machine.MetaMachine')
    return machineClass.getMachine(level, at)
  }
  function smallShape(definition) {
    // Rhino cannot reflect get(index) on Java's package-private ListN.
    var ArrayList = Java.loadClass('java.util.ArrayList')
    var shapes = new ArrayList(definition.getMatchingShapes())
    for (var shapeIndex = 0; shapeIndex < shapes.size(); ++shapeIndex) {
      var blocks = shapes.get(shapeIndex).getBlocks()
      if (blocks.length <= 5 && blocks[0].length <= 5 &&
          blocks[0][0].length <= 5) {
        return blocks
      }
    }
    throw 'No minimum structure preview fits fixture'
  }
  function supply(fake, info) {
    if (info === null) return
    const c = craft(), stack = info.getItemStackForm()
    if (c.empty(stack)) return
    const name = c.id(stack)
    const forbidden = ['minecraft:air', 'gtceu:assembly_line',
      'gtceu:cleanroom']
    if (forbidden.indexOf(name) >= 0) return
    const copy = c.call(stack, ['copy', 'm_41777_'], [])
    const added = c.call(c.inventory(fake), ['add', 'm_36054_'], [copy])
    c.require(added && c.empty(copy), `No space for supply ${name}`)
  }
  function supplyShape(fake, blocks) {
    blocks.forEach(layer => {
      layer.forEach(row => { row.forEach(info => { supply(fake, info) }) })
    })
  }
  function build(machine, fake, target) {
    const c = craft()
    c.require(machine !== null && !machine.isFormed(), 'Not a new controller')
    const definition = machine.getDefinition()
    const blocks = smallShape(definition)
    if (target === 'gtceu:cleanroom') global.oddEvCleanroomSupply(fake)
    if (target !== 'gtceu:cleanroom') supplyShape(fake, blocks)
    c.require(c.actualStack(fake, target) === null, 'Granted controller')
    const pattern = definition.getPatternFactory().get()
    var ctx = {machine: machine, fake: fake, target: target, blocks: blocks}
    global.oddEvFormationDiag.before(ctx)
    pattern.autoBuild(fake, machine.getMultiblockState())
    global.oddEvFormationDiag.after(ctx)
    console.info(`ODD_EV_CONTROLLERS BUILT ${target}`)
    return machine
  }
  return { player: player, place: place, build: build }
})()
