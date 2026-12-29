// The vanilla stations that cook or upgrade one item (docs/ROADMAP.md,
// section 7.10). A plain furnace, the crafting grid and the GregTech machines
// make everything else in the pack, so each of these four stations gets one
// part that goes into a machine part by the dozen, and that no other station
// makes. The parts are in startup_scripts/parts.js.
//
//   campfire       carbon slug     in every LV circuit, through resistors
//   smoker         smoked sawdust  in every MV good circuit, through boards
//   blast furnace  tempered rod    in every MV electric motor
//   smithing       forged plunger  in every MV electric piston

ServerEvents.recipes(event => {
  // Campfire: charcoal dust baked hard. A campfire holds four items and takes
  // thirty seconds for each, so a line of campfires beats one.
  event.campfireCooking('odd:carbon_slug', '#forge:dusts/charcoal', 0, 600)
    .id('odd:campfire/carbon_slug')
  // Every way to make a resistor, from coal, charcoal or carbon dust, takes a
  // slug now. Carbon dust and coal dust were three more routes to the same
  // resistor.
  event.remove({ output: 'gtceu:resistor' })
  const wires = ['#forge:fine_wires/copper', 'gtceu:copper_single_wire']
  wires.forEach((wire, number) => {
    event.shapeless('2x gtceu:resistor',
      ['minecraft:paper', 'gtceu:sticky_resin', wire, 'odd:carbon_slug'])
      .id(`odd:campfire/resistor_${number}`)
  })
  event.recipes.gtceu.assembler('odd:resistor')
    .itemInputs('odd:carbon_slug', '4x #forge:fine_wires/copper')
    .inputFluids('gtceu:glue 100')
    .itemOutputs('2x gtceu:resistor')
    .duration(160)
    .EUt(6)
  event.recipes.gtceu.assembler('odd:resistor_annealed')
    .itemInputs('odd:carbon_slug', '4x #forge:fine_wires/annealed_copper')
    .inputFluids('gtceu:glue 100')
    .itemOutputs('4x gtceu:resistor')
    .duration(160)
    .EUt(6)

  // Smoker: sawdust cured in smoke. The phenolic board takes it
  // (blood_magic.js).
  event.smoking('odd:smoked_sawdust', '#forge:dusts/wood', 0, 100)
    .id('odd:smoking/smoked_sawdust')

  // Blast furnace: an aluminium rod tempered, for the shaft of a motor.
  // GregTech's own motor recipes are gone, in the grid and in the assembler.
  // The motor takes an oiled bearing from the alchemy table (alchemy.js)
  // and separated magnetite (mv_machine_inputs.js). Only an assembler
  // makes it, so neither part can be left out by crafting it by hand.
  event.blasting('odd:tempered_rod', '#forge:rods/aluminium', 0, 100)
    .id('odd:blasting/tempered_rod')
  event.remove({ output: 'gtceu:mv_electric_motor' })
  event.recipes.gtceu.assembler('odd:mv_electric_motor')
    .itemInputs('2x gtceu:copper_single_cable', 'odd:sawn_aluminium_rod',
      'odd:tempered_rod', '#forge:rods/magnetic_steel',
      '4x gtceu:cupronickel_double_wire', 'odd:oiled_bearing',
      'odd:separated_magnetite')
    .itemOutputs('gtceu:mv_electric_motor')
    .duration(100)
    .EUt(30)

  // Smithing table: a rod, a plate and a bolt forged into the plunger of a
  // piston. The bolt takes the place of a smithing template, which no void
  // world contains. The piston's other rod is etched in an alchemy array
  // (alchemy.js), so a piston has no plain rod left.
  event.smithing('odd:forged_plunger', '#forge:bolts/steel',
    '#forge:rods/aluminium', '#forge:plates/aluminium')
    .id('odd:smithing/forged_plunger')
  event.remove({ output: 'gtceu:mv_electric_piston' })
  event.shapeless('gtceu:mv_electric_piston', [
    'odd:sawn_aluminium_rod', 'odd:etched_rod', 'odd:forged_plunger',
    '2x gtceu:copper_single_cable', '3x #forge:plates/aluminium',
    '#forge:small_gears/aluminium', 'gtceu:mv_electric_motor'
  ]).id('odd:smithing/mv_electric_piston')
  event.recipes.gtceu.assembler('odd:mv_electric_piston')
    .itemInputs(
      'odd:sawn_aluminium_rod', 'odd:etched_rod', 'odd:forged_plunger',
      '2x gtceu:copper_single_cable', '3x #forge:plates/aluminium',
      '#forge:small_gears/aluminium', 'gtceu:mv_electric_motor')
    .itemOutputs('gtceu:mv_electric_piston')
    .duration(100)
    .EUt(30)
})

// turtle.place() only clicks a block that is in this tag. With it a turtle
// puts charcoal dust on a campfire
// (kubejs/data/computercraft/lua/rom/programs/turtle/bake.lua).
ServerEvents.tags('block', event => {
  // check_pack: tags
  const clickable = 'computercraft:turtle_can_use' // check_pack: end
  event.add(clickable, 'minecraft:campfire')
})
