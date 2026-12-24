// The ore factory (docs/ROADMAP.md, section 5). It turns a compressed crushed
// stone of the sieving line into the raw ores of that stone, which a void world
// has no other source for. The multiblock itself is in
// startup_scripts/ore_factory.js. An HV energy hatch runs it, so a player needs
// stainless steel, an HV hull and HV motors before the first ore comes out.
//
// Each row is a compressed block and the ores it gives. Granite gives titanium,
// end stone gives tungsten (GregTech places scheelite and tungstate in the
// End), and diorite gives certus quartz in bulk. The first ore of a row is the
// one that the stone is for. Only a playtest settles the amounts.
const ORE_FACTORY_STONES = [
  {
    name: 'granite',
    stone: 'odd:compressed_crushed_granite',
    ores: ['4x gtceu:raw_ilmenite', '2x gtceu:raw_magnetite']
  },
  {
    name: 'end_stone',
    stone: 'odd:compressed_crushed_end_stone',
    ores: ['2x gtceu:raw_scheelite', '2x gtceu:raw_tungstate']
  },
  {
    name: 'diorite',
    stone: 'odd:compressed_crushed_diorite',
    ores: ['4x gtceu:raw_certus_quartz', '2x gtceu:raw_quartzite']
  }
]
const ORE_FACTORY_TICKS = 400
const ORE_FACTORY_EU_PER_TICK = 480

ServerEvents.recipes(event => {
  ORE_FACTORY_STONES.forEach(row => {
    const recipe = event.recipes.gtceu.ore_factory(`odd:${row.name}`)
      .itemInputs(row.stone)
      .duration(ORE_FACTORY_TICKS)
      .EUt(ORE_FACTORY_EU_PER_TICK)
    row.ores.forEach(ore => recipe.itemOutputs(ore))
  })

  // The controller is a hull with the motors and circuits that grind the
  // stone around a stainless steel gear train.
  event.shaped('gtceu:ore_factory', ['PCP', 'MHM', 'GGG'], {
    P: '#forge:plates/stainless_steel',
    C: '#gtceu:circuits/hv',
    M: 'gtceu:hv_electric_motor',
    H: 'gtceu:hv_machine_hull',
    G: 'gtceu:stainless_steel_gear'
  }).id('odd:ore_factory/controller')
})
