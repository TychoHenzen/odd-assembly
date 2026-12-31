// priority: -100000
// Test-server only (not in the pack). Writes the final recipes, with ID, type and
// JSON, to kubejs/exported/recipes.json for scripts/check_pack.py.
//
// It works in two steps because neither event sees everything. The recipes event
// runs after every pack script and has the JSON of each recipe that is still
// there. After that event GregTech still generates recycling recipes, and it puts
// back the ones a script removed, so the loaded event reads GregTech's recipes
// from the game's recipe manager and drops whatever the game did not load.

const ExportJsonOps = Java.loadClass('com.mojang.serialization.JsonOps')
const ExportGTSerializer = Java.loadClass('com.gregtechceu.gtceu.api.recipe.GTRecipeSerializer')

const exportScripted = {}
const exportRemoved = []

ServerEvents.recipes(event => {
  const add = recipe => {
    const id = String(recipe.getOrCreateId())
    if (recipe.removed) {
      exportRemoved.push(id)
      return
    }
    if (recipe.hasChanged()) recipe.serialize()
    exportScripted[id] = recipe.json
  }
  // These collections are read directly because forEachRecipe may run in parallel.
  event.originalRecipes.values().forEach(add)
  event.addedRecipes.forEach(add)
})

// Small exact projection for the World canary; avoid Rhino iterating 46k Gson rows.
function exportEvControllerTest(recipes) {
  const ids = ['odd:extended_crafting/ev_assembly_line',
    'odd:extended_crafting/ev_cleanroom']
  const exact = recipes.filter(recipe => { return ids.indexOf(recipe.id) >= 0 })
  JsonIO.write('kubejs/exported/ev_controller_test.json', { recipes: exact })
}

ServerEvents.loaded(event => {
  const recipes = []
  const missing = []
  event.server.getRecipeManager().getRecipes().forEach(recipe => {
    const id = String(recipe.getId())
    if (recipe.recipeType !== undefined && recipe.tickInputs !== undefined) {
      const encoded = ExportGTSerializer.CODEC.encodeStart(ExportJsonOps.INSTANCE, recipe).result()
      if (encoded.isPresent()) {
        recipes.push({ id: id, type: String(recipe.recipeType.registryName), json: encoded.get() })
        return
      }
    }
    // KubeJS fills in the type of a recipe that a script added only after the recipes event.
    const json = exportScripted[id]
    if (json) recipes.push({ id: id, type: String(json.get('type').getAsString()), json: json })
    else missing.push(id)
  })
  // "missing" holds recipes the game loaded but this script could not write.
  JsonIO.write('kubejs/exported/recipes.json', { recipes: recipes, missing: missing })
  exportEvControllerTest(recipes)
  // Lets check_pack.py tell a removal filter that worked from one naming an ID that never existed.
  JsonIO.write('kubejs/exported/removed_recipe_ids.json', { ids: exportRemoved })
})
