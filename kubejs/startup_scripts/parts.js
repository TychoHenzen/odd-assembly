// The parts that the pack's own gates make (docs/ROADMAP.md, section 7).
// The recipes are in server_scripts/compact_crafting.js,
// server_scripts/create.js and server_scripts/stations.js. The blocks
// among them are in blocks.js.
StartupEvents.registry('item', event => {
  event.create('odd:miniaturized_frame')
    .displayName('Miniaturized Frame')
    // check_pack: ignore
    .parentModel('odd:block/miniaturized_frame')
    // check_pack: end

  // One mechanism for each voltage tier. Create's own item for a half
  // finished part shows how far the assembly is. The tint tells the tiers
  // apart.
  const mechanism = (tier, tint) => {
    event.create(`odd:${tier}_mechanism`)
      .displayName(`${tier.toUpperCase()} Mechanism`)
      // check_pack: ignore
      .texture('create:item/precision_mechanism')
      // check_pack: end
      .color(0, tint)
    // check_pack: types
    event.create(`odd:incomplete_${tier}_mechanism`,
      'create:sequenced_assembly')
      // check_pack: ignore
      .displayName(`Incomplete ${tier.toUpperCase()} Mechanism`)
      .texture('create:item/incomplete_precision_mechanism')
      // check_pack: end
      .color(0, tint)
  }
  mechanism('lv', 0xA0A0A8)
  mechanism('mv', 0x8CC8FF)
  mechanism('hv', 0xE8D49A)
  // check_pack: ignore
  event.create('odd:incomplete_vacuum_tube', 'create:sequenced_assembly')
    .displayName('Incomplete Vacuum Tube')
    .texture('gtceu:item/glass_tube')
  // check_pack: end
})

StartupEvents.registry('item', event => {
  // Small parts of the MV electronics and pumps (docs/ROADMAP.md, section 7.8).
  const part = (name, displayName) => event.create(`odd:${name}`)
    .displayName(displayName)
    // check_pack: ignore
    .texture(`odd:item/${name}`)
    // check_pack: end
  part('silicon_seed', 'Silicon Seed Crystal')
  part('resist_wafer', 'Resist-Coated Wafer')
  part('developed_wafer', 'Developed Wafer')
  part('doped_junction', 'Mana-Doped Junction')
  part('heart_valve', 'Heart Valve')
  part('pocket_anchor', 'Pocket Anchor')
  // What the Ex Nihilo tools and the falling anvil make (docs/ROADMAP.md,
  // section 7.11). Each comes from one form of crafting and nothing else
  // (server_scripts/nihilo.js).
  part('glass_wool', 'Glass Wool')
  part('plant_fibre', 'Plant Fibre')
  part('salt_crust', 'Salt Crust')
  part('carbon_sheet', 'Carbon Sheet')
  // Made in a superheated mixer. The HV machine casing takes them
  // (server_scripts/create.js).
  part('tempered_rivets', 'Tempered Rivets')

  // What a vanilla station makes (docs/ROADMAP.md, section 7.10).
  // The recipes are in server_scripts/stations.js.
  part('carbon_slug', 'Carbon Slug')
  part('smoked_sawdust', 'Smoked Sawdust')
  part('tempered_rod', 'Tempered Aluminium Rod')
  part('forged_plunger', 'Forged Plunger')
  event.create('odd:phenolic_board_fibre')
    .displayName('Fibre-Pressed Phenolic Blank')
    // check_pack: ignore
    .texture('gtceu:item/phenolic_circuit_board')
    // check_pack: end
  event.create('odd:phenolic_board_bonded')
    .displayName('Resin-Bonded Phenolic Blank')
    // check_pack: ignore
    .texture('gtceu:item/phenolic_circuit_board')
    // check_pack: end
  event.create('odd:phenolic_board_fermented')
    .displayName('Fermented Phenolic Blank')
    // check_pack: ignore
    .texture('gtceu:item/phenolic_circuit_board')
    // check_pack: end
})

StartupEvents.registry('item', event => {
  const plate = (name, displayName) => event
    .create(`odd:${name}`)
    .displayName(displayName)
    // check_pack: ignore
    .texture(`odd:item/${name}`)
    // check_pack: end
  plate('heated_lv_casing_plate', 'Heated Steel Casing Plate')
  plate('quenched_lv_casing_plate', 'Quenched Steel Casing Plate')
  plate('heated_mv_casing_plate', 'Heated Aluminium Casing Plate')
  plate('quenched_mv_casing_plate', 'Quenched Aluminium Casing Plate')
})

StartupEvents.registry('fluid', event => {
  event.create('odd:photoresist')
    .displayName('Photoresist')
    .thickTexture(0x96483C)
    .bucketColor(0x96483C)
  // Sticky resin melted in a fired crucible. A resin board bonds with it.
  event.create('odd:molten_resin')
    .displayName('Molten Resin')
    .thickTexture(0xC88A2E)
    .bucketColor(0xC88A2E)
  event.create('odd:brewery_mash')
    .displayName('Brewery Mash')
    .thickTexture(0x8B6B35)
    .bucketColor(0x8B6B35)
  event.create('odd:fermented_mash')
    .displayName('Fermented Mash')
    .thickTexture(0x76613A)
    .bucketColor(0x76613A)
  event.create('odd:collected_air')
    .displayName('Collected Air')
    .thinTexture(0xB9D8E8)
    .bucketColor(0xB9D8E8)
  event.create('odd:scrubbed_air')
    .displayName('Scrubbed Air')
    .thinTexture(0xD5F0F0)
    .bucketColor(0xD5F0F0)
})
