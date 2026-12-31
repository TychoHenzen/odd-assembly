// Blood Magic's EV epoxy-board recipes.
ServerEvents.recipes(event => {
  const etchants = { iron_iii_chloride: 100, sodium_persulfate: 200 }

  // One imbued slate presses two bare epoxy boards. Etching is the next step
  // and takes no additional slate. IV polymer would lock the EV cleanroom.
  event.remove({ output: 'gtceu:epoxy_circuit_board' })
  event.recipes.gtceu.assembler('odd:epoxy_board')
    .itemInputs(
      '2x #forge:plates/epoxy',
      '8x #forge:foils/gold',
      'bloodmagic:infusedslate'
    )
    .itemOutputs('2x gtceu:epoxy_circuit_board')
    .duration(600)
    .EUt(120)
  event.remove({ output: 'gtceu:epoxy_printed_circuit_board' })
  Object.keys(etchants).forEach(fluid => {
    ;['chemical_reactor', 'large_chemical_reactor'].forEach(machine => {
      event.recipes.gtceu[machine](`odd:epoxy_printed_circuit_board_${fluid}`)
        .itemInputs(
          'gtceu:epoxy_circuit_board',
          '4x #forge:foils/silver',
          '2x odd:glass_wool'
        )
        .inputFluids(`gtceu:${fluid} ${etchants[fluid]}`)
        .itemOutputs('gtceu:epoxy_printed_circuit_board')
        .duration(300)
        .EUt(120)
    })
  })
})
