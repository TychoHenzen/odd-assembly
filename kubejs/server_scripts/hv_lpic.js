// Preserve the HV transformer route before the EV cleanroom exists.
ServerEvents.recipes(event => {
  event.forEachRecipe({ id: 'gtceu:cutter/cut_lpic_water' }, recipe => {
    recipe.json.remove('recipeConditions')
    recipe.save()
  })
})
