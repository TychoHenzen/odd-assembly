// Blocks, because a kiln, a blast, a dripstone or a field works on them in the world. The
// textures come from scripts/art/make_textures.py.
StartupEvents.registry('block', event => {
  // check_pack: ignore
  const face = name => `odd:block/${name}`
  // check_pack: end
  function block(name, displayName, sound, tool, hardness) {
    return event.create(`odd:${name}`)
      .displayName(displayName)
      .soundType(sound)
      .hardness(hardness)
      .resistance(hardness)
      // check_pack: tags
      .tagBlock(`minecraft:mineable/${tool}`)
    // check_pack: end
  }

  block('unfired_coke_bricks', 'Unfired Coke Oven Bricks',
    'gravel', 'shovel', 0.8)
    .textureAll(face('unfired_coke_bricks'))
  block('unfired_firebricks', 'Unfired Firebricks',
    'gravel', 'shovel', 0.8)
    .textureAll(face('unfired_firebricks'))
  block('clad_steel', 'Explosion-Clad Steel',
    'metal', 'pickaxe', 4)
    .textureAll(face('clad_steel'))
  block('wiring_harness', 'Wiring Harness',
    'metal', 'pickaxe', 1.5)
    .textureAll(face('wiring_harness'))
  block('crystal_bed', 'Crystal Bed',
    'stone', 'pickaxe', 1.5)
    .textureAll(face('crystal_bed'))
  block('crystal_cluster', 'Grown Crystal Bed',
    'glass', 'pickaxe', 1.5)
    .textureAll(face('crystal_cluster'))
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
  // check_pack: ignore
  block('packed_core_lid', 'Packed Core Lid', 'metal', 'pickaxe', 2)
    .textureAll('gtceu:block/casings/steam/bricked_steel/side')
  block('canned_core_corner', 'Canned Core Corner', 'metal', 'pickaxe', 2)
    .textureAll('gtceu:block/casings/steam/bricked_steel/side')
  // check_pack: end
  ;['forge', 'thermal', 'reaction', 'logic'].forEach(kind => {
    block(`${kind}_core`, `${kind.charAt(0).toUpperCase()}${kind.slice(1)} Core`, 'metal', 'pickaxe', 4)
      .textureAll(face(`${kind}_core`))
  })
})
