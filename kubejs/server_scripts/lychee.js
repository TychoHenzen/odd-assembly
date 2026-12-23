// Lychee's crafting in the world (docs/ROADMAP.md, section 7.3). The turtle program
// "diamonds" runs the second recipe.
ServerEvents.recipes(event => {
  // An anvil that lands on compressed gravel breaks it into crushed ore. The iron mesh gets
  // about as much metal from the same block, together with coal, flint and gems. The anvil
  // needs no mesh, and its ore is already crushed.
  const crushed = (ore, weight) => ({ type: 'drop_item', item: `gtceu:crushed_${ore}_ore`, weight: weight })
  event.custom({
    type: 'lychee:block_crushing',
    // LycheeJS wants this field even when no item has to lie there.
    item_in: [],
    falling_block: 'minecraft:anvil',
    landing_block: 'allthecompressed:gravel_1x',
    post: [
      { type: 'place', block: 'minecraft:air' },
      {
        type: 'random',
        rolls: { min: 1, max: 2 },
        entries: [crushed('iron', 4), crushed('copper', 3), crushed('tin', 2), crushed('sphalerite', 2),
          crushed('lead', 2)]
      }
    ]
  }).id('odd:lychee/crushed_ore_from_gravel')

  // Two coal blocks make a diamond, and one blast makes at most four. A powderbarrel
  // works like TNT here and is easier to get at LV, because TNT needs toluene.
  event.custom({
    type: 'lychee:item_exploding',
    item_in: [{ tag: 'forge:storage_blocks/coal' }, { tag: 'forge:storage_blocks/coal' }],
    post: { type: 'drop_item', item: 'minecraft:diamond' },
    max_repeats: { min: 4, max: 4 }
  }).id('odd:lychee/diamond_from_coal')
})

// turtle.place() only clicks a block that is in this tag. With it a turtle lights the
// explosives with a flint and steel. Redstone does not light a powderbarrel.
ServerEvents.tags('block', event => {
  // check_pack: tags
  const clickable = 'computercraft:turtle_can_use' // check_pack: end
  event.add(clickable, ['gtceu:powderbarrel', 'minecraft:tnt'])
})
