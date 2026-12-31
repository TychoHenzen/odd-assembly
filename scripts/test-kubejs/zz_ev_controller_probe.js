// Explicit hosted World canary. Wait for normal GT formation, never set formed.
(() => {
  const targets = ['gtceu:assembly_line', 'gtceu:cleanroom']
  let pending = [], ticks = 0
  function craft() { return global.oddEvCraft }
  function formation() { return global.oddEvFormation }
  function read(name) {
    return JsonIO.readJson(`kubejs/exported/${name}.json`).getAsJsonObject()
  }
  function controllerRecipes() {
    const entries = read('recipes').getAsJsonArray('recipes')
    const recipes = []
    for (let i = 0; i < entries.size(); ++i) {
      const entry = entries.get(i).getAsJsonObject()
      const id = String(entry.get('id').getAsString())
      if (id === 'odd:extended_crafting/ev_assembly_line' ||
          id === 'odd:extended_crafting/ev_cleanroom') {
        recipes.push(JSON.parse(String(entry)))
      }
    }
    craft().require(recipes.length === 2, 'Missing exact controller exports')
    return recipes
  }
  function controllerTags() {
    const key = 'gtceu:circuits/ev'
    const members = read('item_tags').getAsJsonObject('tags').get(key)
    const tags = {}
    tags[key] = JSON.parse(String(members))
    return tags
  }
  function run(server) {
    const Pos = Java.loadClass('net.minecraft.core.BlockPos')
    const recipes = controllerRecipes(), tags = controllerTags()
    pending = []
    for (let i = 0; i < targets.length; ++i) {
      const target = targets[i], fake = formation().player(server)
      const actual = craft().craft(server, fake, {
        at: new Pos(2 + 2 * i, 72, 2), target: target,
        recipes: recipes, tags: tags
      })
      const machine = formation().place(server, fake, {
        at: new Pos(8, 78 + 12 * i, 8), target: target, actual: actual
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
