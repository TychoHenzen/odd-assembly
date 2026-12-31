// Explicit hosted World canary. Wait for normal GT formation, never set formed.
(() => {
  const targets = ['gtceu:assembly_line', 'gtceu:cleanroom']
  // Actual starter tree ends at y73; Fields fixtures begin at y96.
  const sites = [
    { table: [2, 76, 2], center: [8, 80, 8] },
    { table: [4, 76, 2], center: [8, 90, 8] }
  ]
  let pending = [], ticks = 0
  function craft() { return global.oddEvCraft }
  function formation() { return global.oddEvFormation }
  function read(name) {
    return JSON.parse(String(JsonIO.readString(`kubejs/exported/${name}.json`)))
  }
  function controllerRecipes() {
    const recipes = read('ev_controller_test').recipes
    craft().require(recipes.length === 2,
      `Exact controller exports: ${recipes.length}`)
    return recipes
  }
  function requireEmpty(level, at) {
    const found = level.getBlock(at[0], at[1], at[2])
    const block = String(found.id)
    craft().require(block === 'minecraft:air',
      `Occupied E3 fixture ${at.join(' ')}: ${block}`)
  }
  function guardRow(level, xy, centerZ) {
    for (let z = centerZ - 4; z <= centerZ + 4; ++z) {
      requireEmpty(level, [xy[0], xy[1], z])
    }
  }
  function guardBox(level, c) {
    // Both minimum patterns fit 4 offsets on each axis, including support.
    for (let x = c[0] - 4; x <= c[0] + 4; ++x) {
      for (let y = c[1] - 4; y <= c[1] + 4; ++y) {
        guardRow(level, [x, y], c[2])
      }
    }
  }
  function preflight(server) {
    const level = server.overworld()
    for (const site of sites) {
      requireEmpty(level, site.table)
      guardBox(level, site.center)
    }
  }
  function run(server) {
    const Pos = Java.loadClass('net.minecraft.core.BlockPos')
    const recipes = controllerRecipes(), tags = read('item_tags').tags
    pending = []
    global.oddEvFormationDiag.reset()
    preflight(server)
    for (var siteIndex = 0; siteIndex < targets.length; ++siteIndex) {
      var siteTarget = targets[siteIndex], fake = formation().player(server)
      var table = sites[siteIndex].table, center = sites[siteIndex].center
      var actual = craft().craft(server, fake, {
        at: new Pos(table[0], table[1], table[2]), target: siteTarget,
        recipes: recipes, tags: tags
      })
      var machine = formation().place(server, fake, {
        at: new Pos(center[0], center[1], center[2]),
        target: siteTarget, actual: actual
      })
      pending.push(formation().build(machine, fake, siteTarget))
    }
    ticks = 0
  }
  ServerEvents.commandRegistry(event => {
    const command = event.commands.literal('odd_test_ev_controllers')
      .requires(source => source.hasPermission(2)).executes(context => {
        try {
          console.info('ODD_EV_CONTROLLERS BEGIN')
          run(context.source.server)
          return 1
        } catch (error) {
          pending = []
          console.error(`ODD_EV_CONTROLLERS FAIL ${error}`)
          return 0
        }
      })
    event.register(command)
  })
  ServerEvents.tick(event => {
    if (pending.length === 0) return
    var tickStates = global.oddEvFormationDiag.states(pending)
    if (pending.length === 2 && tickStates[0] && tickStates[1]) {
      pending = []
      targets.forEach(target => {
        console.info(`ODD_EV_CONTROLLERS FORMED ${target}`)
      })
      console.info('ODD_EV_CONTROLLERS DONE')
      return
    }
    if (++ticks >= 400) {
      pending = []
      console.error(`ODD_EV_CONTROLLERS FAIL formed=${tickStates}`)
      global.oddEvFormationDiag.timeout(ticks)
    } else { global.oddEvFormationDiag.waiting(ticks) }
  })
})()
