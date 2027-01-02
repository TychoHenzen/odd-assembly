// IV fiber-reinforced boards pay one demonic slate at the bare-board stage.
// Keep GregTech's original reactor, material, and cleanroom etching recipes.
const IV_BOARD_SLATE = 'bloodmagic:demonslate'

ServerEvents.recipes(event => {
  // check_pack: ignore
  // gtceu:sized is an ingredient type, not a recipe type.
  const slate = Java.loadClass('com.google.gson.JsonParser').parseString(JSON.stringify({
    content: { type: 'gtceu:sized', count: 1, ingredient: { item: IV_BOARD_SLATE } }
  }))
  // check_pack: end
  ;['chemical_reactor', 'large_chemical_reactor'].forEach(machine => {
    const recipeId = `gtceu:${machine}/fiber_board`
    let matches = 0
    event.forEachRecipe({ id: recipeId }, recipe => {
      matches++
      const inputs = recipe.json.getAsJsonObject('inputs')
      const items = inputs ? inputs.getAsJsonArray('item') : null
      if (!items) throw new Error(`IV board slate gate: ${recipeId} has no item inputs`)
      items['add(com.google.gson.JsonElement)'](slate.deepCopy())
      recipe.save()
    })
    if (matches !== 1) {
      throw new Error(`IV board slate gate: expected one ${recipeId}, found ${matches}`)
    }
  })
})
