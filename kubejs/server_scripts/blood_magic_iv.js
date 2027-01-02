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
    event.forEachRecipe({ id: `gtceu:${machine}/fiber_board` }, recipe => {
      const items = recipe.json.getAsJsonObject('inputs').getAsJsonArray('item')
      items['add(com.google.gson.JsonElement)'](slate.deepCopy())
      recipe.save()
    })
  })
})
