// Botania (docs/ROADMAP.md, section 7.5). The mod's own recipes work on a void world,
// because floral fertilizer grows the mystical flowers.
ServerEvents.recipes(event => {
  // It turns mana into Forge Energy, and power must come from GregTech (section 3, rule 7).
  event.remove({ id: 'botania:mana_fluxfield' })

  // An emitter sends, so it takes fire and air. A sensor receives, so it takes water and
  // earth. An emitter fills the whole crafting grid without its runes, so only an assembler
  // makes it. An LV assembler is enough.
  event.remove({ id: 'gtceu:shaped/emitter_mv' })
  event.remove({ id: 'gtceu:assembler/emitter_mv' })
  event.remove({ id: 'gtceu:shaped/sensor_mv' })
  event.remove({ id: 'gtceu:assembler/sensor_mv' })
  event.recipes.gtceu.assembler('odd:mv_emitter')
    .itemInputs('4x #forge:rods/electrum', '2x gtceu:copper_single_cable', '2x #gtceu:circuits/mv',
      '#forge:flawless_gems/emerald', 'botania:rune_fire', 'botania:rune_air')
    .itemOutputs('gtceu:mv_emitter')
    .duration(100)
    .EUt(30)
  event.recipes.gtceu.assembler('odd:mv_sensor')
    .itemInputs('#forge:rods/electrum', '4x #forge:plates/aluminium', '#gtceu:circuits/mv',
      '#forge:flawless_gems/emerald', 'botania:rune_water', 'botania:rune_earth')
    .itemOutputs('gtceu:mv_sensor')
    .duration(100)
    .EUt(30)
  event.shaped('gtceu:mv_sensor', ['PWG', 'PRE', 'XPP'], {
    P: '#forge:plates/aluminium',
    R: '#forge:rods/electrum',
    G: '#forge:flawless_gems/emerald',
    X: '#gtceu:circuits/mv',
    W: 'botania:rune_water',
    E: 'botania:rune_earth'
  }).id('odd:botania/mv_sensor')
})

ServerEvents.tags('item', event => {
  event.add('c:hidden_from_recipe_viewers', 'botania:mana_fluxfield')
})

// turtle.place() only clicks a block that is in this tag. With it a turtle fills the runic
// altar and starts it with a Wand of the Forest.
ServerEvents.tags('block', event => {
  // check_pack: tags
  const clickable = 'computercraft:turtle_can_use' // check_pack: end
  event.add(clickable, 'botania:runic_altar')
})
