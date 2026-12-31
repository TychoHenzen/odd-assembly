// Every EV motor starts with an armature from a 5x5x5 field.
ServerEvents.recipes(event => {
  event.remove({ output: 'gtceu:ev_electric_motor' })
  event.recipes.gtceu.assembler('odd:ev_electric_motor')
    .itemInputs('odd:ev_motor_core', 'gtceu:titanium_rod',
      '4x gtceu:platinum_single_cable', '#gtceu:circuits/ev')
    .itemOutputs('gtceu:ev_electric_motor')
    .duration(200)
    .EUt(1920)
})
