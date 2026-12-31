// Every EV motor starts with an armature from a 5x5x5 field.
ServerEvents.recipes(event => {
  // The tin workstation recipe is the first EV circuit. The cleanroom uses
  // motors and EV circuits, so only its less efficient tin route starts early.
  event.forEachRecipe({ id: 'gtceu:circuit_assembler/workstation_ev' },
    recipe => {
      recipe.json.remove('recipeConditions')
      recipe.save()
    })
  event.remove({ output: 'gtceu:ev_electric_motor' })
  event.recipes.gtceu.assembler('odd:ev_electric_motor')
    .itemInputs('odd:ev_motor_core', 'gtceu:titanium_rod',
      '4x gtceu:platinum_single_cable', '#gtceu:circuits/ev')
    .itemOutputs('gtceu:ev_electric_motor')
    .duration(200)
    .EUt(480)
})
