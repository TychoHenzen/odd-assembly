ServerEvents.recipes(event => {
  event.remove({ id: 'gtceu:cutter/cut_aluminium_block_to_plate' })
  event.remove({
    id: 'gtceu:cutter/cut_aluminium_block_to_plate_distilled_water'
  })
  event.remove({ id: 'gtceu:cutter/cut_aluminium_block_to_plate_water' })
  event.remove({ id: 'gtceu:extruder/extrude_aluminium_to_plate' })
  event.remove({ id: 'gtceu:fluid_solidifier/solidify_aluminium_to_plate' })
  event.remove({ id: 'gtceu:forge_hammer/hammer_aluminium_to_plate' })
  event.remove({ id: 'gtceu:shaped/plate_aluminium' })
  event.remove({ id: 'gtceu:packer/pack_cupronickel_wires_1_0' })
  event.remove({ id: 'gtceu:packer/strip_cupronickel_cable_gt_double' })
  event.remove({
    id: 'gtceu:shapeless/cupronickel_wire_wire_gt_quadruple_splitting'
  })
  event.remove({
    id: 'gtceu:shapeless/cupronickel_wire_wire_gt_single_doubling'
  })
  event.remove({ id: 'gtceu:shaped/stick_long_stick_steel' })
  event.remove({ id: 'gtceu:forge_hammer/hammer_steel_rod_to_long_rod' })
  event.recipes.gtceu.extruder('odd:long_steel_rod')
    .itemInputs('#forge:ingots/steel')
    .notConsumable('gtceu:rod_extruder_mold')
    .itemOutputs('gtceu:long_steel_rod')
    .duration(112)
    .EUt(30)
})
