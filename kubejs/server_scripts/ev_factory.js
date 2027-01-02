// EV factory credits only the team possessing native stock and bank receipt evidence.
(() => {
  var tracked = new Map()
  var banked = null
  var bindTicks = 0

  function sameLocation(a, b) {
    return a && a.pos.equals(b.pos) && a.level.equals(b.level)
  }

  function discover(level, pos, player) {
    var found = global.oddEvFactoryOwner.discovery(level, pos, player)
    if (!found || sameLocation(tracked.get(found.team), found.machine)) return
    tracked.set(found.team, found.machine)
  }

  function key(team) { return global.oddEvFactoryBatch.witnessPrefix + team }

  function credit(data) {
    var team = String(data.teamData().getTeamId())
    if (!banked || !banked.getBoolean(key(team)) || data.getProgress() >= 1) return
    data.setProgress(1)
    banked.remove(key(team))
    console.info('ODD_EV_FACTORY CREDIT ' + team)
  }

  function observe(server, team, machine) {
    var ownership = global.oddEvFactoryOwner
    if (!ownership.available(server, team, machine)) {
      machine.attempt = null
      return
    }
    var controller = ownership.ownedController(machine)
    if (!controller) {
      tracked.delete(team)
      return
    }
    observeController(team, machine, controller)
  }

  function observeController(team, machine, controller) {
    var connected = global.oddEvFactoryPorts.network(controller)
    var values = connected ? global.oddEvFactoryMeasure.measure(connected) : null
    if (!values) {
      machine.attempt = null
      return
    }
    var attempt = global.oddEvFactoryAttempt.continueAttempt(machine.attempt, {
      controller: controller, connected: connected, values: values,
    })
    recordCompletion(team, attempt)
    machine.attempt = banked.getBoolean(key(team)) ? null : attempt
  }

  function recordCompletion(team, attempt) {
    if (!attempt || !attempt.completed) return
    banked.putBoolean(key(team), true)
    tracked.delete(team)
    console.info('ODD_EV_FACTORY BANKED ' + global.oddEvFactoryBatch.outputMarker)
  }

  // Read-only measurements and isolated transition for the disposable World fixture.
  // No tracked teams or FTB progress setters are exposed.
  global.oddEvFactoryTelemetry = {
    connect: controller => global.oddEvFactoryPorts.network(controller),
    snapshot: connected => global.oddEvFactoryMeasure.measure(connected),
    advance: (attempt, values, running) => global.oddEvFactoryProof.advance(attempt, values, running),
  }

  BlockEvents.placed(event => discover(event.level, event.block.pos, event.player))
  BlockEvents.rightClicked(event => discover(event.level, event.block.pos, event.player))
  ServerEvents.tick(event => {
    banked = event.server.persistentData
    if (!global.oddEvFactoryMeasure.initialize()) return
    if (++bindTicks % 20 === 0) global.oddEvFactoryBinding.bind(credit)
    tracked.forEach((value, team) => observe(event.server, team, value))
  })
})()
