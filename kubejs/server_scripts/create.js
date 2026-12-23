// Create (docs/ROADMAP.md, section 7.4). Power only flows from GregTech into Create, so
// nothing here turns rotation into electricity. The electric motor keeps its recipe. The
// stress that Create's own power sources give is in defaultconfigs/create-server.toml.
ServerEvents.recipes(event => {
  event.remove({ id: 'createaddition:mechanical_crafting/alternator' })

  // The vault is the pack's big chest of the steam age (section 10). A silo is an upright
  // vault, and one crafts into the other, so both cost the same.
  const barrel = '#forge:barrels/wooden'
  const bronze = '#forge:plates/bronze'
  event.shaped('create:item_vault', ['B', 'C', 'B'], { B: bronze, C: barrel })
    .id('create:crafting/kinetics/item_vault')
  event.shaped('create_connected:item_silo', ['BCB'], { B: bronze, C: barrel })
    .id('create_connected:crafting/kinetics/item_silo')
})

// JEI and EMI both leave out what this tag holds.
ServerEvents.tags('item', event => {
  event.add('c:hidden_from_recipe_viewers', 'createaddition:alternator')
})
