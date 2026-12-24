// The chisel gate (docs/ROADMAP.md, section 7.9). A chisel turns a block of
// smooth stone into a stone insulator, and nothing else makes one. Every LV
// and MV machine hull takes two. The chiseling itself is data in
// kubejs/data/odd/chiseling_recipes/stone_insulator.json, because Rechiseled
// does not read its recipes from the recipe manager. The MV hull is in
// compact_crafting.js, next to the frame that it also takes.

ServerEvents.recipes(event => {
  // Both ways to make an LV hull take two insulators, one beside each cable.
  event.remove({ id: 'gtceu:shaped/lv_machine_hull' })
  event.remove({ id: 'gtceu:assembler/hull_lv' })
  event.shaped('gtceu:lv_machine_hull', ['PLP', 'CHC', 'I I'], {
    P: '#forge:plates/wrought_iron',
    L: '#forge:plates/steel',
    C: 'gtceu:tin_single_cable',
    H: 'gtceu:lv_machine_casing',
    I: 'odd:stone_insulator'
  }).id('odd:chisel/lv_machine_hull')
  event.recipes.gtceu.assembler('odd:lv_machine_hull')
    .itemInputs(
      'gtceu:lv_machine_casing',
      '2x gtceu:tin_single_cable',
      '2x odd:stone_insulator'
    )
    .inputFluids('gtceu:polyethylene 288')
    .itemOutputs('gtceu:lv_machine_hull')
    .duration(50)
    .EUt(16)
})
