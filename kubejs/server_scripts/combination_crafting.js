// Combination crafting (docs/ROADMAP.md, section 7.2). The crafting core takes
// the item on top of it and the items on the pedestals around it, and uses
// Forge Energy up while it works. A GregTech cable that touches the core gives
// it that energy, because GregTech turns EU into FE on its cables itself
// (4 FE per EU, so an MV cable of 128 EU per tick gives 512 FE per tick, the
// rate below).
//
// The first product is the catalyst of the HV field core's field: a manasteel
// ingot on the core, and a pearl of Botania's mana and a reinforced slate of
// Blood Magic on the pedestals.

// ASSUMPTION: 51200 FE at 512 FE per tick (100 ticks of work) is a starting
// value, which a playtest settles.
ServerEvents.recipes(event => {
  event.custom({
    type: 'extendedcrafting:combination',
    input: { item: 'botania:manasteel_ingot' },
    ingredients: [
      { item: 'botania:mana_pearl' },
      { item: 'bloodmagic:reinforcedslate' }
    ],
    result: { item: 'odd:field_catalyst' },
    powerCost: 51200,
    powerRate: 512
  }).id('odd:extended_crafting/field_catalyst')
})
