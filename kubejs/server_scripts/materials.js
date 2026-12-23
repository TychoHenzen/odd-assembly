// One set of metals. GregTech owns every metal that vanilla does not have.
// config/almostunified/unify.json converts the other mods' recipes, and this script
// removes what Ex Nihilo makes itself.

// Four Ex Nihilo pieces make one of these. Ex Nihilo's own recipes already give vanilla
// raw iron, copper and gold.
const RAW_ORE_FROM_PIECES = {
  tin: 'gtceu:raw_tin',
  lead: 'gtceu:raw_lead',
  nickel: 'gtceu:raw_nickel',
  silver: 'gtceu:raw_silver',
  platinum: 'gtceu:raw_platinum',
  // Raw aluminium and not bauxite, because splitting bauxite needs an MV electrolyzer,
  // and that needs aluminium. Bauxite drops from the sieve for its gallium.
  aluminum: 'gtceu:raw_aluminium',
  // GregTech has no raw ore for these two metals. These ores contain them.
  zinc: 'gtceu:raw_sphalerite',
  uranium: 'gtceu:raw_uraninite'
}

// Almost Unified turns these into GregTech's own items in every recipe, so nothing makes
// them. create:sturdy_sheet is an obsidian plate. Create's raw zinc only comes from ore.
const UNIFIED = {
  create: [
    'zinc_ingot', 'brass_ingot', 'zinc_nugget', 'brass_nugget', 'copper_nugget', 'copper_sheet', 'brass_sheet',
    'iron_sheet', 'golden_sheet', 'sturdy_sheet', 'powdered_obsidian', 'zinc_block', 'brass_block', 'raw_zinc',
    'raw_zinc_block'
  ],
  createaddition: [
    'electrum_ingot', 'electrum_nugget', 'electrum_sheet', 'electrum_block', 'zinc_sheet', 'copper_rod',
    'iron_rod', 'gold_rod', 'brass_rod', 'electrum_rod', 'diamond_grit'
  ],
  bloodmagic: ['coalsand', 'coppersand', 'goldsand', 'ironsand', 'saltpeter', 'sulfur']
}

// AllTheCompressed adds these for mods that are not in the pack, so nothing crafts them.
const ABSENT_COMPRESSED = [
  'allthemodium_block', 'aluminum_block', 'ancient_log_0', 'ancient_stone', 'atm_star_block',
  'blaze_block', 'blazing_crystal_block', 'bronze_block', 'conductive_alloy_block',
  'constantan_block', 'copper_alloy_block', 'dark_steel_block', 'electrum_block',
  'end_steel_block', 'ender_pearl_block', 'enderium_block', 'energetic_alloy_block',
  'energized_steel_block', 'flint_block', 'invar_block', 'iridium_block', 'lead_block',
  'lumium_block', 'nether_star_block', 'nickel_block', 'niotic_crystal_block',
  'nitro_crystal_block', 'osmium_block', 'peridot_block', 'platinum_block',
  'pulsating_alloy_block', 'redstone_alloy_block', 'ruby_block', 'sapphire_block',
  'signalum_block', 'silver_block', 'soularium_block', 'spirited_crystal_block', 'steel_block',
  'tin_block', 'unobtainium_allthemodium_alloy_block', 'unobtainium_block',
  'unobtainium_vibranium_alloy_block', 'uraninite_block', 'uranium_block',
  'vibranium_allthemodium_alloy_block', 'vibranium_block', 'vibrant_alloy_block', 'wax_block',
  'zinc_block'
]

ServerEvents.recipes(event => {
  Object.keys(RAW_ORE_FROM_PIECES).forEach(metal => {
    event.remove({ id: `exnihilosequentia:ens_raw_${metal}` })
    event.shaped(RAW_ORE_FROM_PIECES[metal], ['xx', 'xx'], { x: `exnihilosequentia:${metal}_pieces` })
      .id(`odd:raw_ore/${metal}`)
    event.remove({ id: `exnihilosequentia:ens_${metal}_ingot` })
    event.remove({ id: `exnihilosequentia:ens_${metal}_ingot_blast` })
  })
  Object.keys(RAW_ORE_FROM_PIECES).concat('copper').forEach(metal => {
    event.remove({ id: `exnihilosequentia:ens_${metal}_nugget` })
    event.remove({ id: `exnihilosequentia:ens_${metal}_ingot_from_nugget` })
  })
  // These have no block to compress, so their recipes are broken.
  ABSENT_COMPRESSED.forEach(block => {
    event.remove({ id: `allthecompressed:compress/${block}_1x` })
    event.remove({ id: `allthecompressed:decompress/${block}_1x` })
  })
})

// JEI and EMI both leave out what this tag holds.
ServerEvents.tags('item', event => {
  // check_pack: tags
  const hidden = 'c:hidden_from_recipe_viewers' // check_pack: end
  Object.keys(RAW_ORE_FROM_PIECES).forEach(metal => {
    event.add(hidden, [
      `exnihilosequentia:raw_${metal}`,
      `exnihilosequentia:${metal}_ingot`,
      `exnihilosequentia:${metal}_nugget`
    ])
  })
  event.add(hidden, 'exnihilosequentia:copper_nugget')
  Object.keys(UNIFIED).forEach(mod => event.add(hidden, UNIFIED[mod].map(item => `${mod}:${item}`)))

  ABSENT_COMPRESSED.forEach(block => {
    for (let level = 1; level <= 9; level++) event.add(hidden, `allthecompressed:${block}_${level}x`)
  })
})

// GregTech works out what an item recycles into after the scripts ran, so removing such a
// recipe does nothing. When an item has two recipes it adds the parts of both: a maintenance
// hatch, made of 8 steel, melted into 16. These copies of its recipes replace the parts that
// it noted before with their own.
ServerEvents.recipes(event => {
  const replace = (name, output, inputs, ticks, eu) => {
    event.remove({ id: `gtceu:assembler/${name}` })
    return event.recipes.gtceu.assembler(`odd:${name}`).itemInputs(inputs).itemOutputs(output)
      .duration(ticks).EUt(eu).removePreviousMaterialInfo()
  }
  replace('maintenance_hatch', 'gtceu:maintenance_hatch', ['gtceu:lv_machine_hull'], 100, 30).circuit(8).addMaterialInfo(true)
  // Five iron and not GregTech's four, because a chest or hopper minecart gives back five.
  replace('minecart', 'minecraft:minecart', ['4x #forge:plates/iron', '4x #forge:rings/iron'], 100, 4)
    .addMaterialInfo(true)
  // These only drop their recycling data, because GregTech would count the iron twice.
  ;['chest', 'furnace', 'hopper', 'tnt'].forEach(load => {
    replace(`${load}_minecart`, `minecraft:${load}_minecart`, ['minecraft:minecart', `minecraft:${load}`], 100, 4)
  })
})
