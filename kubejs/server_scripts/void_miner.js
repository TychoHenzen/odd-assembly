// The first EV source for a void world (docs/ROADMAP.md, sections 4 and 5).
const VOID_MINER_EUT = 1920

ServerEvents.recipes(event => {
  event.recipes.gtceu.void_miner('odd:tungsten')
    .itemOutputs('4x gtceu:raw_tungstate')
    .duration(1200)
    .EUt(VOID_MINER_EUT)
  event.recipes.gtceu.void_miner('odd:platinum_group_sludge')
    .itemOutputs('4x gtceu:platinum_group_sludge_dust')
    .duration(2400)
    .EUt(VOID_MINER_EUT)

  event.recipes.gtceu.chemical_reactor('odd:recover_platinum')
    .itemInputs('4x gtceu:platinum_group_sludge_dust')
    .inputFluids('#forge:sulfuric_acid 1000')
    .itemOutputs('4x gtceu:raw_platinum', '2x gtceu:iridium_dust',
      '2x gtceu:osmium_dust')
    .duration(400)
    .EUt(480)

  event.shaped('gtceu:void_miner', ['TCT', 'MHM', 'GGG'], {
    T: '#forge:plates/titanium',
    C: '#gtceu:circuits/ev',
    M: 'gtceu:ev_electric_motor',
    H: 'gtceu:ev_machine_hull',
    G: 'gtceu:titanium_gear'
  }).id('odd:void_miner/controller')
})
