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
  // The HV machines keep using Botania's runes after MV.
  event.remove({ output: 'gtceu:hv_emitter' })
  event.recipes.gtceu.assembler('odd:hv_emitter')
    .itemInputs('4x #forge:rods/chromium', '2x gtceu:gold_single_cable',
      '2x #gtceu:circuits/hv', '#forge:gems/ender_eye',
      'botania:rune_spring', 'botania:rune_summer')
    .itemOutputs('gtceu:hv_emitter')
    .duration(100)
    .EUt(30)
  event.remove({ output: 'gtceu:hv_sensor' })
  event.recipes.gtceu.assembler('odd:hv_sensor')
    .itemInputs('#forge:rods/chromium', '4x #forge:plates/stainless_steel',
      '#gtceu:circuits/hv', '#forge:gems/ender_eye',
      'botania:rune_autumn', 'botania:rune_winter')
    .itemOutputs('gtceu:hv_sensor')
    .duration(100)
    .EUt(30)
  // EV emitters and sensors use Terrasteel from the Terrestrial Agglomeration Plate.
  event.remove({ output: 'gtceu:ev_emitter' })
  event.recipes.gtceu.assembler('odd:ev_emitter')
    .itemInputs('4x #forge:rods/titanium', '2x gtceu:platinum_single_cable',
      '2x #gtceu:circuits/ev', 'botania:terrasteel_ingot')
    .itemOutputs('gtceu:ev_emitter')
    .duration(200)
    .EUt(120)
  event.remove({ output: 'gtceu:ev_sensor' })
  event.recipes.gtceu.assembler('odd:ev_sensor')
    .itemInputs('#forge:rods/titanium', '4x #forge:plates/titanium',
      '#gtceu:circuits/ev', 'botania:terrasteel_ingot')
    .itemOutputs('gtceu:ev_sensor')
    .duration(200)
    .EUt(120)
  event.shaped('gtceu:mv_sensor', ['PWG', 'PRE', 'XPP'], {
    P: '#forge:plates/aluminium',
    R: '#forge:rods/electrum',
    G: '#forge:flawless_gems/emerald',
    X: '#gtceu:circuits/mv',
    W: 'botania:rune_water',
    E: 'botania:rune_earth'
  }).id('odd:botania/mv_sensor')

  // The orechid grows ore in stone for mana, 17500 for each block. On stone it now gives
  // GregTech ores that the sieve hides behind a low chance. On deepslate it keeps vanilla's.
  // The mod asks for pixie dust, which only the elves of a later tier sell.
  event.remove({ type: 'botania:orechid', id: /botania:orechid\/(?!deepslate_).*/ })
  const ORECHID = {
    bauxite: 20, galena: 12, sphalerite: 12, garnierite: 12,
    stibnite: 10, vanadium_magnetite: 10, certus_quartz: 10, chromite: 8,
    cobaltite: 8, molybdenite: 6, cinnabar: 5, uraninite: 4, cooperite: 3
  }
  Object.keys(ORECHID).forEach(ore => event.custom({
    type: 'botania:orechid',
    input: { type: 'block', block: 'minecraft:stone' },
    output: { type: 'block', block: `gtceu:${ore}_ore` },
    weight: ORECHID[ore]
  }).id(`odd:botania/orechid_${ore}`))
  event.remove({ id: 'botania:petal_apothecary/orechid' })
  event.custom({
    type: 'botania:petal_apothecary',
    ingredients: [
      { tag: 'botania:petals/gray' }, { tag: 'botania:petals/gray' }, { tag: 'botania:petals/yellow' },
      { tag: 'botania:petals/yellow' }, { tag: 'botania:petals/green' }, { tag: 'botania:petals/red' },
      { item: 'botania:rune_earth' }, { item: 'botania:rune_mana' }, { item: 'botania:redstone_root' }
    ],
    output: { item: 'botania:orechid' },
    reagent: { tag: 'botania:seed_apothecary_reagent' }
  }).id('odd:botania/orechid')
})

ServerEvents.tags('item', event => {
  event.add('c:hidden_from_recipe_viewers', 'botania:mana_fluxfield')
  // A marimorphosis makes one of eight kinds of stone, by the biome. Every MV
  // hull takes a block of any of them.
  const biomes = ['plains', 'forest', 'taiga', 'swamp', 'desert', 'mesa',
    'mountain', 'fungal']
  biomes.forEach(biome => {
    event.add('odd:metamorphic_stones', `botania:metamorphic_${biome}_stone`)
  })
})

// turtle.place() only clicks a block that is in this tag. With it a turtle fills the runic
// altar and starts it with a Wand of the Forest, and fills the brewery.
ServerEvents.tags('block', event => {
  // check_pack: tags
  const clickable = 'computercraft:turtle_can_use' // check_pack: end
  event.add(clickable, ['botania:runic_altar', 'botania:brewery'])
})
