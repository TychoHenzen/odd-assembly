// Blood Magic's alchemy table, alchemy array and Alchemical Reaction Chamber
// each make a part that an MV machine part takes (docs/ROADMAP.md, section
// 7.6). GregTech's own recipes for the motor and the piston go, so no hand
// route and no second route is left. The pump takes its gasket in
// blood_magic.js.
ServerEvents.recipes(event => {
  // The table mixes two steel rings and plant oil into four bearings. A
  // weak blood orb is enough. Every motor takes one.
  event.custom({
    type: 'bloodmagic:alchemytable',
    input: [
      { tag: 'forge:rings/steel' },
      { tag: 'forge:rings/steel' },
      { item: 'bloodmagic:plantoil' }
    ],
    output: { item: 'odd:oiled_bearing', count: 4 },
    syphon: 500,
    ticks: 100,
    upgradeLevel: 1
  }).id('odd:blood_magic/oiled_bearing')
  event.remove({ id: 'gtceu:shaped/electric_motor_mv' })
  event.remove({ id: 'gtceu:assembler/electric_motor_mv' })
  event.recipes.gtceu.assembler('odd:mv_electric_motor')
    .itemInputs('2x gtceu:copper_single_cable', '2x #forge:rods/aluminium',
      '#forge:rods/magnetic_steel', '4x gtceu:cupronickel_double_wire',
      'odd:oiled_bearing')
    .itemOutputs('gtceu:mv_electric_motor')
    .duration(100)
    .EUt(30)

  // A rod that lies in an alchemy array with a slate vial takes a rune. The
  // piston takes it in place of one of its two aluminium rods.
  event.custom({
    type: 'bloodmagic:array',
    baseinput: { tag: 'forge:rods/aluminium' },
    addedinput: { item: 'bloodmagic:slate_vial' },
    output: { item: 'odd:etched_rod' },
    // check_pack: ignore
    texture: 'bloodmagic:textures/models/alchemyarrays/bindingarray.png'
    // check_pack: end
  }).id('odd:blood_magic/etched_rod')
  event.remove({ id: 'gtceu:shaped/electric_piston_mv' })
  event.remove({ id: 'gtceu:assembler/electric_piston_mv' })
  event.recipes.gtceu.assembler('odd:mv_electric_piston')
    .itemInputs('#forge:rods/aluminium', 'odd:etched_rod',
      '2x gtceu:copper_single_cable', '3x #forge:plates/aluminium',
      '#forge:small_gears/aluminium', 'gtceu:mv_electric_motor')
    .itemOutputs('gtceu:mv_electric_piston')
    .duration(100)
    .EUt(30)

  // The chamber cuts a gasket out of a rubber plate with a cutting fluid.
  // The pump takes one.
  event.custom({
    type: 'bloodmagic:arc',
    consumeingredient: false,
    input: { tag: 'forge:plates/rubber' },
    inputsize: 1,
    mainoutputchance: 0.0,
    output: { item: 'odd:cut_gasket' },
    tool: { tag: 'bloodmagic:arc/cuttingfluid' }
  }).id('odd:blood_magic/cut_gasket')
})
