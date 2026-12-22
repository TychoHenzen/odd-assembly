// Test-server only (not in the pack): writes every registered item ID for quest authoring.
ServerEvents.loaded(event => {
  JsonIO.write('kubejs/exported/item_ids.json', { ids: Item.getTypeList() })
})
