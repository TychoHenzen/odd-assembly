// EV factory credits only the team possessing native stock and bank receipt evidence.
(() => {
  var tracked = new Map()
  var earned = Object.create(null)
  var bindTicks = 0

  function sameLocation(a, b) {
    return a && a.pos.equals(b.pos) && a.level.equals(b.level)
  }

  function discover(level, pos, player) {
    var found = global.oddEvFactoryOwner.discovery(level, pos, player)
    if (!found || sameLocation(tracked.get(found.team), found.machine)) return
    tracked.set(found.team, found.machine)
  }

  function credit(data) {
    var team = String(data.teamData().getTeamId())
    if (!earned[team] || data.getProgress() >= 1) return
    data.setProgress(1)
    delete earned[team]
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
    machine.attempt = earned[team] ? null : attempt
  }

  function recordCompletion(team, attempt) {
    if (!attempt || !attempt.completed) return
    earned[team] = true
    tracked.delete(team)
    console.info('ODD_EV_FACTORY BANKED item=1 fluid=3000')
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
    if (!global.oddEvFactoryMeasure.initialize()) return
    if (++bindTicks % 20 === 0) global.oddEvFactoryBinding.bind(credit)
    tracked.forEach((value, team) => observe(event.server, team, value))
  })
})()
