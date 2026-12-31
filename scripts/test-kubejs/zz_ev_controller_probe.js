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
  function controllerTags() {
    return read('item_tags').tags
  }
  function requireEmpty(level, x, y, z) {
    const block = String(level.getBlock(x, y, z).id)
    craft().require(block === 'minecraft:air',
      `Occupied E3 fixture ${x} ${y} ${z}: ${block}`)
  }
  function preflight(server) {
    const level = server.overworld()
    for (const site of sites) {
      const table = site.table, c = site.center
      requireEmpty(level, table[0], table[1], table[2])
      // Both minimum GT patterns are at most 5 on each axis. Guard every
      // possible controller-relative offset including the temporary support.
      for (let x = c[0] - 4; x <= c[0] + 4; ++x) {
        for (let y = c[1] - 4; y <= c[1] + 4; ++y) {
          for (let z = c[2] - 4; z <= c[2] + 4; ++z) {
            requireEmpty(level, x, y, z)
          }
        }
      }
    }
  }
  function run(server) {
    const Pos = Java.loadClass('net.minecraft.core.BlockPos')
    const recipes = controllerRecipes(), tags = controllerTags()
    pending = []
    preflight(server)
    for (let i = 0; i < targets.length; ++i) {
      const target = targets[i], fake = formation().player(server)
      const table = sites[i].table, c = sites[i].center
      const actual = craft().craft(server, fake, {
        at: new Pos(table[0], table[1], table[2]), target: target,
        recipes: recipes, tags: tags
      })
      const machine = formation().place(server, fake, {
        at: new Pos(c[0], c[1], c[2]), target: target, actual: actual
      })
      pending.push(formation().build(machine, fake, target))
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
    const formed = pending.every(machine => { return machine.isFormed() })
    if (pending.length === 2 && formed) {
      targets.forEach(target => {
        console.info(`ODD_EV_CONTROLLERS FORMED ${target}`)
      })
      console.info('ODD_EV_CONTROLLERS DONE')
      pending = []
      return
    }
    if (++ticks >= 400) {
      const state = pending.map(m => { return m.isFormed() })
      console.error(`ODD_EV_CONTROLLERS FAIL formed=${state}`)
      pending = []
    }
  })
})()
