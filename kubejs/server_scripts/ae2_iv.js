// IV AE2 storage keeps the original assembler materials, voltage and time.
// A native timed Ender Crafter finishes the 256k component from three 64k ones.
ServerEvents.recipes(event => {
  event.remove({ output: 'ae2:cell_component_256k' })
  event.recipes.gtceu.assembler('odd:iv_storage_substrate')
    .itemInputs(['ae2:calculation_processor', '#gtceu:circuits/iv'])
    .inputFluids('gtceu:soldering_alloy 144')
    .itemOutputs('odd:iv_storage_substrate')
    .duration(400)
    .EUt(7680)
  event.custom({
    type: 'extendedcrafting:shaped_ender_crafter',
    craftingTime: 60,
    pattern: [' C ', 'CSC'],
    key: { C: { item: 'ae2:cell_component_64k' }, S: { item: 'odd:iv_storage_substrate' } },
    result: { item: 'ae2:cell_component_256k' }
  }).id('odd:ender_crafter/cell_component_256k')
})
