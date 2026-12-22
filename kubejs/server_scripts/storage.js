// Storage before AE2, in tiers (docs/ROADMAP.md, section 10):
//   ULV    wooden drawers, Tom's storage terminal, inventory connector and cables
//   Steam  drawer upgrades from bronze, then wrought iron, then steel
//   LV     drawer controllers, Tom's crafting terminal and wireless terminal
//   MV     the last drawer upgrade and the advanced wireless terminal
// Recipes that this script does not name keep the mods' own, which need nothing beyond
// steam. Each replacement keeps the ID of the recipe it replaces.
ServerEvents.recipes(event => {
  // check_pack: recipes
  const tomsRecipes = [
    'toms_storage:storage_terminal', 'toms_storage:inventory_connector',
    'toms_storage:inventory_cable_connector', 'toms_storage:crafting_terminal',
    'toms_storage:wireless_terminal', 'toms_storage:adv_wireless_terminal'
  ]
  // check_pack: end
  tomsRecipes.forEach(id => event.remove({ id: id }))
  // Functional Storage names its recipes after the item they make.
  const replaceDrawerPart = (item, pattern, key) => {
    event.remove({ id: item })
    event.shaped(item, pattern, key).id(item)
  }
  const planks = '#minecraft:planks'
  const chest = '#forge:chests/wooden'
  const drawer = '#functionalstorage:drawer'
  const redstone = '#forge:dusts/redstone'
  const lvCircuit = '#gtceu:circuits/lv'
  const mvCircuit = '#gtceu:circuits/mv'

  // ULV. The mod asks for comparators, a diamond and an ender pearl here.
  event.shaped('toms_storage:ts.storage_terminal',
    ['PRP', 'GCG', 'PRP'], { P: planks, R: redstone, G: '#forge:glass', C: chest })
    .id('toms_storage:storage_terminal')
  event.shaped('toms_storage:ts.inventory_connector',
    ['PIP', 'CRC', 'PIP'], { P: planks, I: '#forge:ingots/iron', R: redstone, C: chest })
    .id('toms_storage:inventory_connector')
  event.shaped('toms_storage:ts.inventory_cable_connector',
    [' R ', 'ICI', ' P '], { P: planks, I: '#forge:ingots/iron', R: redstone, C: 'toms_storage:ts.inventory_cable' })
    .id('toms_storage:inventory_cable_connector')

  // Steam. The upgrades keep the mod's names, so the copper upgrade is made of bronze.
  const upgrade = (id, plate, base) => replaceDrawerPart(id,
    ['PPP', 'CDC', 'PPP'], { P: plate, C: chest, D: base })
  upgrade('functionalstorage:copper_upgrade', '#forge:plates/bronze', drawer)
  upgrade('functionalstorage:gold_upgrade', '#forge:plates/wrought_iron', 'functionalstorage:copper_upgrade')
  upgrade('functionalstorage:diamond_upgrade', '#forge:plates/steel', 'functionalstorage:gold_upgrade')

  // LV.
  const controller = (id, frame, core) => replaceDrawerPart(id,
    ['IBI', 'CDC', 'IBI'], { I: frame, B: lvCircuit, C: drawer, D: core })
  controller('functionalstorage:storage_controller', '#forge:plates/steel', 'minecraft:comparator')
  controller('functionalstorage:framed_storage_controller', 'minecraft:iron_nugget', 'minecraft:comparator')
  controller('functionalstorage:controller_extension', '#forge:plates/steel', 'minecraft:repeater')
  controller('functionalstorage:framed_controller_extension', 'minecraft:iron_nugget', 'minecraft:repeater')
  event.shaped('toms_storage:ts.crafting_terminal',
    ['SCS', 'WTW', 'SCS'], { S: '#forge:plates/steel', C: lvCircuit, W: 'minecraft:crafting_table', T: 'toms_storage:ts.storage_terminal' })
    .id('toms_storage:crafting_terminal')
  event.shaped('toms_storage:ts.wireless_terminal',
    ['SCS', 'ETE', 'SCS'], { S: '#forge:plates/steel', C: lvCircuit, E: '#forge:ender_pearls', T: 'toms_storage:ts.storage_terminal' })
    .id('toms_storage:wireless_terminal')

  // MV. Both were smithing recipes with a template that no void world contains.
  replaceDrawerPart('functionalstorage:netherite_upgrade',
    ['ACA', 'ADA', 'ACA'], { A: '#forge:plates/aluminium', C: mvCircuit, D: 'functionalstorage:diamond_upgrade' })
  event.shaped('toms_storage:ts.adv_wireless_terminal',
    ['ACA', 'ETE', 'ACA'], { A: '#forge:plates/aluminium', C: mvCircuit, E: '#forge:ender_pearls', T: 'toms_storage:ts.wireless_terminal' })
    .id('toms_storage:adv_wireless_terminal')
})
