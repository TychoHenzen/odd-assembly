// The detached non-default decode proves the native field without registering another recipe.
global.oddIvSerializer = (() => {
  var lower = 'ae2:cell_component_64k', substrate = 'odd:iv_storage_substrate'
  var finalItem = 'ae2:cell_component_256k', recipeId = 'odd:ender_crafter/cell_component_256k'
  function api() { return global.oddIvNative }
  function call(object, names, args) { return api().call(object, names, args) }
  function need(ok, message) { api().need(ok, message) }
  function recipeName(recipe) { return '' + call(recipe, ['getId', 'm_6423_'], []) }
  function lookup(manager, name) {
    var Resource = Java.loadClass('net.minecraft.resources.ResourceLocation')
    return call(manager, ['byKey', 'm_44043_'], [new Resource(name)])
  }
  function serializerControl(server) {
    var manager = call(server.overworld(), ['getRecipeManager', 'm_7465_'], [])
    var actual = lookup(manager, recipeId)
    need(actual.isPresent(), 'Missing native 256k Ender recipe')
    var recipe = actual.get(), controlId = 'odd:iv_storage_serializer_control'
    need(recipe.getCraftingTime() === 60, 'Native recipe time is not 60 seconds')
    need(!lookup(manager, controlId).isPresent(), 'Serializer control unexpectedly registered')
    var serializer = call(recipe, ['getSerializer', 'm_7707_'], [])
    var Resource = Java.loadClass('net.minecraft.resources.ResourceLocation')
    var JsonParser = Java.loadClass('com.google.gson.JsonParser')
    var data = JsonParser.parseString(JSON.stringify({ craftingTime: 37, pattern: [' C ', 'CSC'],
      key: { C: { item: lower }, S: { item: substrate } }, result: { item: finalItem } })).getAsJsonObject()
    var decoded = call(serializer, ['fromJson', 'm_6729_'], [new Resource(controlId), data])
    need(decoded.getCraftingTime() === 37, 'Native serializer ignored non-default craftingTime')
    need(recipeName(decoded) === controlId && !lookup(manager, controlId).isPresent(), 'Control registered')
    console.info('ODD_IV_STORAGE SERIALIZER_CONTROL 37 PRODUCTION 60 unregistered')
  }
  return {run: serializerControl}
})()
