// The two parts of the HV field generators (docs/ROADMAP.md, section 7.1). The
// textures come from scripts/art/make_textures.py.
StartupEvents.registry('item', event => {
  // The catalyst of the field core's field. Combination crafting makes it
  // (server_scripts/combination_crafting.js).
  event.create('odd:field_catalyst')
    .displayName('Field Catalyst')
    // check_pack: ignore
    .texture('odd:item/field_catalyst')
    // check_pack: end

  event.create('odd:ev_motor_core')
    .displayName('EV Motor Core')
    // check_pack: ignore
    .texture('odd:item/ev_motor_core')
    // check_pack: end
})

StartupEvents.registry('block', event => {
  // The core that every field generator takes. A miniaturization field makes
  // it, and like the cores of MV it is a block.
  event.create('odd:field_core')
    .displayName('Field Core')
    .soundType('metal')
    .hardness(4)
    .resistance(4)
    // check_pack: tags
    .tagBlock('minecraft:mineable/pickaxe')
    // check_pack: end
    // check_pack: ignore
    .textureAll('odd:block/field_core')
    // check_pack: end
})
