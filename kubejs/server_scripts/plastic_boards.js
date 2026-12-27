// Every plastic grade keeps its chemistry and reactor choices, but takes one
// reinforced slate and makes two bare boards from twice GregTech's other inputs.
ServerEvents.recipes(event => {
  event.remove({ output: 'gtceu:plastic_circuit_board' })
  const plastics = [
    'polyethylene',
    'polyvinyl_chloride',
    'polybenzimidazole',
    'polytetrafluoroethylene'
  ]
  plastics.forEach(plastic => {
    ;['chemical_reactor', 'large_chemical_reactor'].forEach(machine => {
      event.recipes.gtceu[machine](`odd:plastic_board_${plastic}_${machine}`)
        .itemInputs(
          `2x #forge:plates/${plastic}`,
          '8x #forge:foils/copper',
          'bloodmagic:reinforcedslate'
        )
        .inputFluids('#forge:sulfuric_acid 500')
        .itemOutputs('2x gtceu:plastic_circuit_board')
        .duration(500)
        .EUt(30)
    })
  })
})
