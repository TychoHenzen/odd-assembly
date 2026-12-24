// The parts that the pack's own gates make (docs/ROADMAP.md, section 7). The recipes are in
// server_scripts/compact_crafting.js, server_scripts/create.js and server_scripts/stations.js.
StartupEvents.registry('item', event => {
  event.create('odd:miniaturized_frame')
    .displayName('Miniaturized Frame')
    // check_pack: ignore
    .parentModel('odd:block/miniaturized_frame')
    // check_pack: end

  // One mechanism for each voltage tier. Create's own item for a half finished part shows
  // how far the assembly is. The tint tells the tiers apart.
  const mechanism = (tier, tint) => {
    event.create(`odd:${tier}_mechanism`)
      .displayName(`${tier.toUpperCase()} Mechanism`)
      // check_pack: ignore
      .texture('create:item/precision_mechanism')
      // check_pack: end
      .color(0, tint)
    // check_pack: types
    event.create(`odd:incomplete_${tier}_mechanism`, 'create:sequenced_assembly')
      // check_pack: ignore
      .displayName(`Incomplete ${tier.toUpperCase()} Mechanism`)
      .texture('create:item/incomplete_precision_mechanism')
      // check_pack: end
      .color(0, tint)
  }
  mechanism('lv', 0xA0A0A8)
  mechanism('mv', 0x8CC8FF)
  // check_pack: ignore
  event.create('odd:incomplete_vacuum_tube', 'create:sequenced_assembly')
    .displayName('Incomplete Vacuum Tube')
    .texture('gtceu:item/glass_tube')
  // check_pack: end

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

  // What a vanilla station makes (docs/ROADMAP.md, section 7.10). The recipes are in
  // server_scripts/stations.js.
  part('carbon_slug', 'Carbon Slug')
  part('smoked_sawdust', 'Smoked Sawdust')
  part('tempered_rod', 'Tempered Aluminium Rod')
  part('forged_plunger', 'Forged Plunger')
})

StartupEvents.registry('fluid', event => {
  event.create('odd:photoresist')
    .displayName('Photoresist')
    .thickTexture(0x96483C)
    .bucketColor(0x96483C)
})

// Blocks, because a kiln, a blast, a dripstone or a field works on them in the world. The
// textures come from scripts/art/make_textures.py.
StartupEvents.registry('block', event => {
  // check_pack: ignore
  const face = name => `odd:block/${name}`
  // check_pack: end
  const block = (name, displayName, sound, tool, hardness) => event.create(`odd:${name}`)
    .displayName(displayName)
    .soundType(sound)
    .hardness(hardness)
    .resistance(hardness)
    // check_pack: tags
    .tagBlock(`minecraft:mineable/${tool}`)
  // check_pack: end

  block('unfired_coke_bricks', 'Unfired Coke Oven Bricks', 'gravel', 'shovel', 0.8).textureAll(face('unfired_coke_bricks'))
  block('unfired_firebricks', 'Unfired Firebricks', 'gravel', 'shovel', 0.8).textureAll(face('unfired_firebricks'))
  block('clad_steel', 'Explosion-Clad Steel', 'metal', 'pickaxe', 4).textureAll(face('clad_steel'))
  block('wiring_harness', 'Wiring Harness', 'metal', 'pickaxe', 1.5).textureAll(face('wiring_harness'))
  block('crystal_bed', 'Crystal Bed', 'stone', 'pickaxe', 1.5).textureAll(face('crystal_bed'))
  block('crystal_cluster', 'Grown Crystal Bed', 'glass', 'pickaxe', 1.5).textureAll(face('crystal_cluster'))
  // The only part that a chisel makes (docs/ROADMAP.md, section 7.9). The
  // model is a stack of ribbed discs on a pin, like the insulator that holds
  // a wire on a power pole. A chisel only takes blocks, so the part is a
  // block. Nothing else in the pack places it.
  block('stone_insulator', 'Stone Insulator', 'stone', 'pickaxe', 1.5)
    // check_pack: ignore
    .model('odd:block/stone_insulator')
    // check_pack: end
    .notSolid()
    .renderType('cutout')
    .box(3, 0, 3, 13, 16, 13, true)
  ;['cupronickel', 'kanthal'].forEach(metal => {
    const name = `${metal}_winding`
    block(name, `${metal.charAt(0).toUpperCase()}${metal.slice(1)} Winding`, 'metal', 'pickaxe', 2)
      .textureAll(face(name))
      .textureSide('up', face(`${name}_top`))
      .textureSide('down', face(`${name}_top`))
  })
  ;['forge', 'thermal', 'reaction', 'logic'].forEach(kind => {
    block(`${kind}_core`, `${kind.charAt(0).toUpperCase()}${kind.slice(1)} Core`, 'metal', 'pickaxe', 4)
      .textureAll(face(`${kind}_core`))
  })
})
