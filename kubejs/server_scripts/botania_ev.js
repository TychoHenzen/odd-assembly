// EV emitters and sensors use Terrasteel from the Terrestrial Agglomeration Plate.
ServerEvents.recipes(event => {
  event.remove({ output: 'gtceu:ev_emitter' })
  event.recipes.gtceu.assembler('odd:ev_emitter')
    .itemInputs(
      '4x #forge:rods/titanium',
      '2x gtceu:platinum_single_cable',
      '2x #gtceu:circuits/ev',
      'botania:terrasteel_ingot'
    )
    .itemOutputs('gtceu:ev_emitter')
    .duration(200)
    .EUt(120)
  event.remove({ output: 'gtceu:ev_sensor' })
  event.recipes.gtceu.assembler('odd:ev_sensor')
    .itemInputs(
      '#forge:rods/titanium',
      '4x #forge:plates/titanium',
      '#gtceu:circuits/ev',
      'botania:terrasteel_ingot'
    )
    .itemOutputs('gtceu:ev_sensor')
    .duration(200)
    .EUt(120)
})
