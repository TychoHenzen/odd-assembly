// The sifter needs a second input slot for the mesh and nine outputs for the sieve
// tables in server_scripts/sifting.js. GregTech's own limits are 1 and 6.
// check_pack: ignore
GTCEuStartupEvents.registry('gtceu:recipe_type', event => {
  // check_pack: end
  // Item inputs, item outputs, fluid inputs, fluid outputs.
  GTRecipeTypes.SIFTER_RECIPES.setMaxIOSize(2, 9, 0, 0)
})
