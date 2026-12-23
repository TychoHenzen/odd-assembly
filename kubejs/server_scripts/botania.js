// Botania (docs/ROADMAP.md, section 7.5). The mod's own recipes work on a void world,
// because floral fertilizer grows the mystical flowers.
ServerEvents.recipes(event => {
  // It turns mana into Forge Energy, and power must come from GregTech (section 3, rule 7).
  event.remove({ id: 'botania:mana_fluxfield' })
})

ServerEvents.tags('item', event => {
  event.add('c:hidden_from_recipe_viewers', 'botania:mana_fluxfield')
})
