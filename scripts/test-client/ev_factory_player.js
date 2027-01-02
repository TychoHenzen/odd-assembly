// Offline real client, normal survival place and interact packets only.
(() => {
  var Minecraft = Java.loadClass('net.minecraft.client.Minecraft')
  var Pos = Java.loadClass('net.minecraft.core.BlockPos')
  var Hand = Java.loadClass('net.minecraft.world.InteractionHand')
  var Vec3 = Java.loadClass('net.minecraft.world.phys.Vec3')
  var Hit = Java.loadClass('net.minecraft.world.phys.BlockHitResult')
  var Direction = Java.loadClass('net.minecraft.core.Direction')
  var ticks = 0, pending = null, age = 0, stopped = false

  function send(player, stage) { player.sendData('odd_ev_player', {stage: stage}) }

  function fail(error) {
    stopped = true
    console.error('ODD_EV_PLAYER FAILED ' + error)
  }

  function interact(player) {
    var mode = Minecraft.getInstance().gameMode
    if (String(mode.getPlayerMode().getName()) !== 'survival') throw 'Player not survival'
    var hit = pending === 'place'
      ? new Hit(new Vec3(8.5, 238, 7.5), Direction.UP, new Pos(8, 237, 7), false)
      : new Hit(new Vec3(8.5, 238.5, 7), Direction.NORTH, new Pos(8, 238, 7), false)
    mode.useItemOn(player, Hand.MAIN_HAND, hit)
  }

  NetworkEvents.dataReceived('odd_ev_player', event => {
    var stage = String(event.data.getString('stage'))
    if (stage === 'failed') return fail('server rejected actual fixture')
    if (stage === 'done') {
      stopped = true
      console.info('ODD_EV_PLAYER DONE ' + String(event.data.getString('label')))
      return
    }
    if (stage !== 'place' && stage !== 'interact') return fail('unknown stage')
    pending = stage
    age = 0
  })

  ClientEvents.tick(event => {
    if (stopped) return
    try {
      var player = event.getPlayer()
      if (++ticks === 120) send(player, 'hello')
      if (ticks > 12000) return fail('player test timeout')
      if (!pending) return
      if (++age === 20) interact(player)
      if (age === 40) {
        send(player, pending === 'place' ? 'placed' : 'clicked')
        pending = null
      }
    } catch (error) { fail(error) }
  })
})()
