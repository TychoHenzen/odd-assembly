// Lychee's crafting in the world (docs/ROADMAP.md, sections 7.3 and 7.8). Each kind of craft is
// its own automation problem: anvils that fall, bricks that bake over smoke, pools that run
// dry, blasts, lightning and water that drips from a stalactite.
//
// Write a block as { blocks: ['id'] }. LycheeJS turns a plain string into an empty predicate
// for "block_in", "source_block" and "target_block", which then matches every block or none.
// Recipes that tick at random also need the mod Kiwi.
const lycheeBlock = id => ({ blocks: [id] })
const lycheeDrop = (item, count) => ({ type: 'drop_item', item: item, count: count || 1 })
const lycheePlace = block => ({ type: 'place', block: block })
// How many items one bucket of a pool treats on average before the pool is empty.
const lycheeDrain = items => ({
  type: 'place', block: 'minecraft:air', contextual: { type: 'chance', chance: 1 / items }
})

// Metals that have a storage block. An anvil flattens one into eight plates and a splash of
// scrap, where a hammer by hand wastes half of the metal.
const ANVIL_PLATES = {
  'minecraft:iron_block': 'gtceu:iron_plate', 'minecraft:copper_block': 'gtceu:copper_plate',
  'minecraft:gold_block': 'gtceu:gold_plate', 'gtceu:tin_block': 'gtceu:tin_plate',
  'gtceu:bronze_block': 'gtceu:bronze_plate', 'gtceu:wrought_iron_block': 'gtceu:wrought_iron_plate',
  'gtceu:steel_block': 'gtceu:steel_plate', 'gtceu:lead_block': 'gtceu:lead_plate',
  'gtceu:silver_block': 'gtceu:silver_plate', 'gtceu:invar_block': 'gtceu:invar_plate'
}

ServerEvents.recipes(event => {
  // An anvil that lands on a compressed block breaks it into one or two crushed ores. A sieve
  // gets about as much from the same block, together with coal, flint and gems. The anvil
  // needs no mesh, and its ore is already crushed.
  const crack = (name, block, ores) => event.custom({
    type: 'lychee:block_crushing',
    // LycheeJS wants this field even when no item has to lie there.
    item_in: [],
    falling_block: 'minecraft:anvil',
    landing_block: block,
    post: [
      lycheePlace('minecraft:air'),
      {
        type: 'random',
        rolls: { min: 1, max: 2 },
        entries: Object.keys(ores).map(ore => ({
          type: 'drop_item', item: `gtceu:crushed_${ore}_ore`, weight: ores[ore]
        }))
      }
    ]
  }).id(`odd:lychee/crushed_ore_from_${name}`)
  crack('gravel', 'allthecompressed:gravel_1x', { iron: 4, copper: 3, tin: 2, sphalerite: 2, lead: 2 })
  crack('andesite', 'odd:compressed_crushed_andesite', { stibnite: 4, pyrolusite: 4, realgar: 1, bauxite: 1 })
  crack('diorite', 'odd:compressed_crushed_diorite', {
    certus_quartz: 4, vanadium_magnetite: 2, sapphire: 2, cobaltite: 1
  })
  crack('granite', 'odd:compressed_crushed_granite', { cassiterite: 4, tetrahedrite: 4, ruby: 2 })

  Object.keys(ANVIL_PLATES).forEach(block => event.custom({
    type: 'lychee:block_crushing',
    item_in: [],
    falling_block: 'minecraft:anvil',
    landing_block: block,
    post: [lycheePlace('minecraft:air'), lycheeDrop(ANVIL_PLATES[block], 8)]
  }).id(`odd:lychee/flatten_${block.split(':')[1]}`))
  // A coal block under an anvil flattens into eight carbon sheets, which line
  // every MV machine casing (create.js). Nothing else makes a sheet.
  event.custom({
    type: 'lychee:block_crushing',
    item_in: [],
    falling_block: 'minecraft:anvil',
    landing_block: 'minecraft:coal_block',
    post: [lycheePlace('minecraft:air'), lycheeDrop('odd:carbon_sheet', 8)]
  }).id('odd:lychee/carbon_sheet')

  // The clamp kiln. A block bakes on a random tick while the smoke of a lit campfire reaches
  // it. Smoke passes two layers of bricks and no more, so a kiln grows wide and not high. The
  // furnace no longer bakes these bricks. Every coke oven, blast furnace, coil and thermal
  // core takes some.
  const bake = (name, raw, baked) => event.custom({
    type: 'lychee:random_block_ticking',
    block_in: lycheeBlock(raw),
    contextual: { type: 'location', predicate: { smokey: true } },
    post: lycheePlace(baked)
  }).id(`odd:lychee/bake_${name}`)
  event.remove({ id: 'gtceu:smelting/coke_oven_brick' })
  event.remove({ id: 'gtceu:smelting/fireclay_brick' })
  event.remove({ id: 'gtceu:shaped/casing_coke_bricks' })
  event.remove({ id: 'gtceu:compressor/coke_bricks' })
  event.remove({ id: 'gtceu:shaped/casing_primitive_bricks' })
  event.shaped('odd:unfired_coke_bricks', ['CC', 'CC'], { C: 'gtceu:compressed_coke_clay' })
    .id('odd:lychee/unfired_coke_bricks')
  event.shaped('odd:unfired_firebricks', ['CC', 'CC'], { C: 'gtceu:compressed_fireclay' })
    .id('odd:lychee/unfired_firebricks')
  bake('coke_bricks', 'odd:unfired_coke_bricks', 'gtceu:coke_oven_bricks')
  bake('firebricks', 'odd:unfired_firebricks', 'gtceu:firebricks')
  // Mud dries too, so clay does not have to come from the sieve.
  bake('clay', 'minecraft:mud', 'minecraft:clay')

  // Pools. An item that lies in a pool soaks for a few seconds, one at a time, and now and
  // then the pool is used up. Whoever keeps the pool full decides how fast the line runs.
  const dip = (name, input, pool, seconds, post) => event.custom({
    type: 'lychee:item_inside',
    item_in: input,
    block_in: lycheeBlock(pool),
    time: seconds,
    post: post
  }).id(`odd:lychee/${name}`)

  // Every LV circuit starts as a wood plate in a pool of latex. GregTech's ways around it go.
  event.remove({ id: 'gtceu:shaped/coated_board' })
  event.remove({ id: 'gtceu:shapeless/coated_board_1x' })
  event.remove({ id: 'gtceu:assembler/basic_circuit_board' })
  dip('dip_resin_board', { tag: 'forge:plates/wood' }, 'odd:latex', 2,
    [lycheeDrop('gtceu:resin_circuit_board'), lycheeDrain(8)])
  event.recipes.gtceu.assembler('odd:resin_printed_circuit_board')
    .itemInputs('gtceu:resin_circuit_board', '4x #forge:foils/copper')
    .itemOutputs('gtceu:resin_printed_circuit_board')
    .duration(100)
    .EUt(7)
  // Bare wire comes out as cable, without an alloy smelter or sulfur. A bucket covers about as
  // much wire as the rubber from the same latex would.
  ;['tin', 'copper', 'red_alloy'].forEach(metal =>
    dip(`dip_${metal}_cable`, { item: `gtceu:${metal}_single_wire` }, 'odd:latex', 2,
      [lycheeDrop(`gtceu:${metal}_single_cable`), lycheeDrain(3)]))
  event.shapeless('odd:polyethylene_bucket', ['gtceu:polyethylene_bucket'])
    .id('odd:lychee/polyethylene_bucket')
  event.remove({ output: 'gtceu:gold_single_cable' })
  dip('dip_gold_cable', { item: 'gtceu:gold_single_wire' }, 'odd:polyethylene', 2,
    [lycheeDrop('gtceu:gold_single_cable'), lycheeDrain(8)])
  dip('soak_treated_wood', { tag: 'minecraft:planks' }, 'gtceu:creosote', 3,
    [lycheeDrop('gtceu:treated_wood_planks'), lycheeDrain(8)])
  dip('quench_kanthal', { item: 'gtceu:hot_kanthal_ingot' }, 'minecraft:water', 8,
    [lycheeDrop('gtceu:kanthal_ingot'), lycheeDrain(8)])

  // Two coal blocks make a diamond, and one blast makes at most four. A powderbarrel
  // works like TNT here and is easier to get at LV, because TNT needs toluene.
  event.custom({
    type: 'lychee:item_exploding',
    item_in: [{ tag: 'forge:storage_blocks/coal' }, { tag: 'forge:storage_blocks/coal' }],
    post: lycheeDrop('minecraft:diamond'),
    max_repeats: { min: 4, max: 4 }
  }).id('odd:lychee/diamond_from_coal')
  // A blast also welds two metals that no furnace joins. Each field of forge
  // or thermal cores takes ten clad blocks, and a blast makes twelve.
  event.custom({
    type: 'lychee:item_exploding',
    item_in: [{ tag: 'forge:storage_blocks/aluminium' }, { tag: 'forge:storage_blocks/steel' }],
    post: lycheeDrop('odd:clad_steel', 3),
    max_repeats: { min: 4, max: 4 }
  }).id('odd:lychee/clad_steel')

  // Lightning on a lightning rod charges certus quartz for AE2 (ae2.js). A storm strikes a
  // rod many times, and each strike charges at most 16 gems.
  const strike = (name, input, output) => event.custom({
    type: 'lychee:lightning_channeling',
    item_in: [{ item: input }],
    post: lycheeDrop(output),
    max_repeats: { min: 16, max: 16 }
  }).id(`odd:lychee/${name}`)
  strike('charged_certus', 'gtceu:certus_quartz_gem', 'ae2:charged_certus_quartz_crystal')
  // Steel is too hard for a small polarizer. Every MV motor takes a magnetic
  // steel rod, so a factory moves on from storms to Create's Tesla coil, which
  // eats LV power. The coil's own recipe takes a magnetic steel rod
  // (create.js), so the first one comes from a storm or from an HV polarizer.
  strike('magnetic_steel_rod', 'gtceu:steel_rod', 'gtceu:magnetic_steel_rod')
  event.custom({
    type: 'createaddition:charging',
    input: { item: 'gtceu:steel_rod', count: 1 },
    result: { item: 'gtceu:magnetic_steel_rod', count: 1 },
    energy: 8000,
    maxChargeRate: 400
  }).id('odd:create/magnetic_steel_rod')
  event.remove({ id: 'gtceu:polarizer/polarize_steel_rod' })
  event.recipes.gtceu.polarizer('odd:magnetic_steel_rod')
    .itemInputs('#forge:rods/steel')
    .itemOutputs('gtceu:magnetic_steel_rod')
    .duration(28)
    .EUt(480)

  // Silicon needs a seed to grow on. Water that drips from a stalactite turns a crystal bed
  // into a grown one. Mining that gives two seeds and the bed back (see the loot table below).
  // The bed takes two blocks of 81 dirt. The island holds 81 in all, 55 dirt
  // and 26 grass blocks that drop dirt, so a bed always needs a compost barrel.
  event.recipes.gtceu.assembler('odd:crystal_bed')
    .itemInputs('4x #forge:dusts/silicon', '4x #forge:dusts/quartzite',
      'minecraft:clay', '2x allthecompressed:dirt_2x')
    .itemOutputs('odd:crystal_bed')
    .duration(100)
    .EUt(16)
  event.custom({
    type: 'lychee:dripstone_dripping',
    source_block: lycheeBlock('minecraft:water'),
    target_block: lycheeBlock('odd:crystal_bed'),
    post: lycheePlace('odd:crystal_cluster')
  }).id('odd:lychee/crystal_cluster')

  // Wafers. A silicon wafer takes a coat of photoresist in a pool or from Create's spout.
  // Then it develops in clear water under strong light, which is the sun by day and lamps at
  // any time. The laser engraver only takes a developed wafer (electronics.js).
  dip('coat_wafer', { item: 'gtceu:silicon_wafer' }, 'odd:photoresist', 3,
    [lycheeDrop('odd:resist_wafer'), lycheeDrain(8)])
  event.custom({
    type: 'lychee:item_inside',
    item_in: { item: 'odd:resist_wafer' },
    block_in: lycheeBlock('minecraft:water'),
    time: 5,
    contextual: { type: 'location', predicate: { light: { light: { min: 12 } } } },
    post: lycheeDrop('odd:developed_wafer')
  }).id('odd:lychee/developed_wafer')
})

ServerEvents.blockLootTables(event => {
  event.addBlock('odd:crystal_cluster', table => {
    table.addPool(pool => {
      pool.addItem(Item.of('odd:silicon_seed', 2))
    })
    table.addPool(pool => {
      pool.addItem('odd:crystal_bed')
    })
  })
})

// turtle.place() only clicks a block that is in this tag. With it a turtle lights the
// explosives with a flint and steel. Redstone does not light a powderbarrel.
ServerEvents.tags('block', event => {
  // check_pack: tags
  const clickable = 'computercraft:turtle_can_use' // check_pack: end
  event.add(clickable, ['gtceu:powderbarrel', 'minecraft:tnt'])
})
