// Sieving by hand and in the GregTech sifter. Both come from the table below, so they
// always give the same drops.
//
// Each row is a drop and the chance that each mesh adds. A mesh also rolls the chances
// of all weaker meshes, because the pack keeps Ex Nihilo's flattenSieveRecipes option
// on. An iron mesh therefore gives string + flint + iron.
//
// A block can have at most nine drops, which is how many the sifter holds.

const SIEVE_TABLES = {
  'minecraft:gravel': [
    ['minecraft:flint', { string: 0.25, flint: 0.25 }],
    ['minecraft:coal', { flint: 0.125, iron: 0.075 }],
    ['exnihilosequentia:iron_pieces', { flint: 0.1, iron: 0.15, diamond: 0.25 }],
    ['exnihilosequentia:copper_pieces', { flint: 0.1, iron: 0.1, diamond: 0.15 }],
    ['exnihilosequentia:tin_pieces', { flint: 0.05, iron: 0.075, diamond: 0.1 }],
    ['exnihilosequentia:zinc_pieces', { flint: 0.05, iron: 0.05, diamond: 0.1 }],
    ['exnihilosequentia:lead_pieces', { flint: 0.05, iron: 0.05, diamond: 0.1 }],
    ['minecraft:diamond', { iron: 0.008, diamond: 0.016 }],
    ['gtceu:raw_emerald', { iron: 0.008, diamond: 0.016 }]
  ],
  'minecraft:sand': [
    ['minecraft:cactus', { string: 0.05 }],
    ['minecraft:sugar_cane', { string: 0.05 }],
    ['minecraft:cocoa_beans', { string: 0.03 }],
    ['exnihilosequentia:gold_pieces', { flint: 0.05, iron: 0.075, diamond: 0.15 }],
    ['exnihilosequentia:silver_pieces', { flint: 0.05, iron: 0.075, diamond: 0.1 }],
    ['gtceu:raw_salt', { flint: 0.05, iron: 0.05 }],
    ['gtceu:raw_saltpeter', { flint: 0.05, iron: 0.05 }],
    ['gtceu:raw_nether_quartz', { iron: 0.1, diamond: 0.1 }],
    ['gtceu:raw_apatite', { iron: 0.05, diamond: 0.05 }]
  ],
  'exnihilosequentia:dust': [
    ['minecraft:bone_meal', { string: 0.2 }],
    ['minecraft:gunpowder', { string: 0.07 }],
    ['gtceu:tiny_sulfur_dust', { string: 0.2, flint: 0.1 }],
    ['minecraft:redstone', { flint: 0.1, iron: 0.125, diamond: 0.25 }],
    ['gtceu:raw_sulfur', { flint: 0.05, iron: 0.05 }],
    ['gtceu:raw_lapis', { flint: 0.05, iron: 0.025 }],
    ['exnihilosequentia:nickel_pieces', { flint: 0.05, iron: 0.075, diamond: 0.1 }],
    ['minecraft:glowstone_dust', { iron: 0.0625 }],
    ['minecraft:blaze_powder', { iron: 0.05 }]
  ],
  // Aluminium, and the arsenic and antimony for the first diodes and solder.
  'exnihilosequentia:crushed_andesite': [
    ['gtceu:raw_stibnite', { flint: 0.05, iron: 0.05 }],
    ['gtceu:raw_pyrolusite', { flint: 0.05, iron: 0.05 }],
    ['exnihilosequentia:aluminum_pieces', { iron: 0.2, diamond: 0.2 }],
    ['gtceu:raw_bauxite', { iron: 0.075, diamond: 0.1 }],
    ['gtceu:raw_realgar', { iron: 0.05, diamond: 0.05 }],
    ['gtceu:raw_graphite', { iron: 0.05, diamond: 0.05 }]
  ],
  'exnihilosequentia:crushed_diorite': [
    ['minecraft:amethyst_shard', { string: 0.05, flint: 0.05, iron: 0.05, diamond: 0.05 }],
    ['gtceu:raw_certus_quartz', { iron: 0.1, diamond: 0.1 }],
    ['gtceu:raw_sapphire', { iron: 0.05, diamond: 0.05 }],
    ['gtceu:raw_cobaltite', { iron: 0.05, diamond: 0.05 }],
    ['gtceu:raw_vanadium_magnetite', { iron: 0.05, diamond: 0.05 }],
    ['exnihilosequentia:platinum_pieces', { diamond: 0.05 }]
  ],
  'exnihilosequentia:crushed_granite': [
    ['gtceu:raw_cassiterite', { flint: 0.1, iron: 0.1 }],
    ['gtceu:raw_tetrahedrite', { flint: 0.1, iron: 0.1 }],
    ['gtceu:raw_ruby', { flint: 0.05, iron: 0.05, diamond: 0.05 }],
    ['exnihilosequentia:uranium_pieces', { iron: 0.05, diamond: 0.1 }]
  ],
  // The last two keep Ex Nihilo's own drops, so that the sifter can run them too.
  'exnihilosequentia:crushed_netherrack': [
    ['exnihilosequentia:netherrack_pebble', { string: 0.6 }],
    ['exnihilosequentia:crimson_nylium_spores', { string: 0.05 }],
    ['exnihilosequentia:warped_nylium_spores', { string: 0.05 }],
    ['exnihilosequentia:gold_pieces', { flint: 0.25, iron: 0.25, diamond: 0.4 }],
    ['minecraft:netherite_scrap', { iron: 0.004, diamond: 0.008 }]
  ],
  'exnihilosequentia:crushed_end_stone': [
    ['exnihilosequentia:end_stone_pebble', { string: 0.6 }],
    ['minecraft:ender_pearl', { iron: 0.005, diamond: 0.01, emerald: 0.015, netherite: 0.02 }],
    ['minecraft:chorus_flower', { diamond: 0.01, emerald: 0.02, netherite: 0.05 }]
  ]
}

// Nine blocks make one compressed block. It gives eight times the drops of one block
// in a single sift, and weaker meshes than iron cannot hold it.
const COMPRESSED = {
  'minecraft:gravel': 'allthecompressed:gravel_1x',
  'minecraft:sand': 'allthecompressed:sand_1x',
  'exnihilosequentia:dust': 'odd:compressed_dust',
  'exnihilosequentia:crushed_andesite': 'odd:compressed_crushed_andesite',
  'exnihilosequentia:crushed_diorite': 'odd:compressed_crushed_diorite',
  'exnihilosequentia:crushed_granite': 'odd:compressed_crushed_granite',
  'exnihilosequentia:crushed_netherrack': 'odd:compressed_crushed_netherrack',
  'exnihilosequentia:crushed_end_stone': 'odd:compressed_crushed_end_stone'
}
const COMPRESSED_YIELD = 8

// Weakest first.
const MESH_ORDER = ['string', 'flint', 'iron', 'diamond', 'emerald', 'netherite']

const pathOf = id => id.split(':')[1]

// Turns a table into the one for its compressed block: every chance times eight, and
// the chances of the meshes below iron become part of the iron mesh's chance.
function compressedTable(table) {
  return table.map(row => {
    const chances = {}
    Object.keys(row[1]).forEach(mesh => {
      const holder = MESH_ORDER.indexOf(mesh) < 2 ? 'iron' : mesh
      chances[holder] = (chances[holder] || 0) + row[1][mesh] * COMPRESSED_YIELD
    })
    return [row[0], chances]
  })
}

// Ex Nihilo ignores the item count of a sieve result and always drops one, but it rolls
// every entry in "rolls" on its own. So 2.4 drops become two sure rolls and one of 0.4.
function rollsFor(chances) {
  const rolls = []
  MESH_ORDER.filter(mesh => chances[mesh]).forEach(mesh => {
    // Rounding hides the noise of floating point sums, such as 0.30000000000000004.
    let left = Math.round(chances[mesh] * 10000) / 10000
    while (left >= 1) {
      rolls.push({ chance: 1.0, mesh: mesh })
      left = Math.round((left - 1) * 10000) / 10000
    }
    if (left > 0) rolls.push({ chance: left, mesh: mesh })
  })
  return rolls
}

function addSieving(event, block, table) {
  table.forEach(row => {
    event.custom({
      type: 'exnihilosequentia:sifting',
      input: { item: block },
      result: { item: row[0] },
      rolls: rollsFor(row[1])
    }).id(`odd:sieve/${pathOf(block)}/${pathOf(row[0])}`)
  })
}

// One sifter recipe for each mesh that changes the drops. The mesh is an input that is
// not used up. A mesh that adds nothing new works in the recipe of the one below it.
function addSifting(event, block, table, seconds) {
  const steps = MESH_ORDER.filter(mesh => table.some(row => row[1][mesh]))
  steps.forEach((mesh, step) => {
    const first = MESH_ORDER.indexOf(mesh)
    const last = step + 1 < steps.length ? MESH_ORDER.indexOf(steps[step + 1]) : MESH_ORDER.length
    const recipe = event.recipes.gtceu.sifter(`odd:${pathOf(block)}_${mesh}_mesh`)
      .itemInputs(block)
      .notConsumable(Ingredient.of(MESH_ORDER.slice(first, last).map(name => `exnihilosequentia:${name}_mesh`)))
      .duration(seconds * 20)
      .EUt(16)
    table.forEach(row => {
      const average = MESH_ORDER.slice(0, first + 1).reduce((sum, name) => sum + (row[1][name] || 0), 0)
      if (average === 0) return
      // One stack at one chance per drop, because each output needs a slot of its own.
      const count = Math.ceil(average - 0.00001)
      const chance = Math.round(average / count * 10000)
      if (chance >= 10000) recipe.itemOutputs(`${count}x ${row[0]}`)
      else recipe.chancedOutput(`${count}x ${row[0]}`, chance, 0)
    })
  })
}

ServerEvents.recipes(event => {
  // The table replaces Ex Nihilo's own drops for its blocks. Sieving in water stays.
  event.forEachRecipe({ type: 'exnihilosequentia:sifting' }, recipe => {
    const input = recipe.json.get('input').getAsJsonObject().get('item')
    const water = recipe.json.get('waterlogged')
    if (input && SIEVE_TABLES[input.getAsString()] && !(water && water.getAsBoolean())) {
      event.remove({ id: recipe.getId() })
    }
  })
  // GregTech's gravel recipe needs no mesh, so it would skip the mesh tiers.
  event.remove({ id: 'gtceu:sifter/gravel_sifting' })

  Object.keys(SIEVE_TABLES).forEach(block => {
    const table = SIEVE_TABLES[block]
    addSieving(event, block, table)
    addSifting(event, block, table, 2)
    const bigTable = compressedTable(table)
    addSieving(event, COMPRESSED[block], bigTable)
    addSifting(event, COMPRESSED[block], bigTable, 10)
  })

  // AllTheCompressed has recipes for its own blocks.
  Object.keys(COMPRESSED).filter(block => COMPRESSED[block].startsWith('odd:')).forEach(block => {
    event.shaped(COMPRESSED[block], ['###', '###', '###'], { '#': block }).id(`odd:compress/${pathOf(block)}`)
    event.shapeless(`9x ${block}`, [COMPRESSED[block]]).id(`odd:decompress/${pathOf(block)}`)
  })
})
