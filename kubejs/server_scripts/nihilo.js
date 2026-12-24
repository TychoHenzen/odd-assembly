// Ex Nihilo's other tools and the falling anvil (docs/ROADMAP.md, section
// 7.10). Each of the six makes one part that a machine or a circuit needs by
// the dozen, and no other recipe makes it, so a player has to use every tool
// at some point between the island and MV:
//
//   hammer   glass            glass wool    every printed phenolic board
//   crook    jungle leaves    plant fibre   every MV pump
//   crucible sticky resin     molten resin  every bare phenolic board
//   barrel   sea water, lava  salt crust    every AE2 processor
//   compost  plant matter     dirt          every crystal bed
//   anvil    a coal block     carbon sheet  every MV machine casing
//
// The recipes that take the parts are in blood_magic.js, ae2.js, lychee.js
// and create.js. The anvil's own recipe is in lychee.js with the other anvil
// crafts. Write an Ex Nihilo ingredient as { item: 'id' }.
ServerEvents.recipes(event => {
  // Dirt comes from a compost barrel and from nothing else. Sifting coarse
  // dirt gives back more dirt than it takes, and a macerator turns bio chaff
  // into dirt, which are two ways around the barrel.
  event.remove({ id: 'exnihilosequentia:sifting/ens_dirt' })
  event.remove({ id: 'gtceu:macerator/dirt_from_bio_chaff' })

  // A hammer cracks a block of glass into four tufts of wool. Nothing else
  // crushes glass.
  event.custom({
    type: 'exnihilosequentia:crushing',
    input: { item: 'minecraft:glass' },
    results: [{ item: 'odd:glass_wool', count: 4, chance: 1.0 }]
  }).id('odd:nihilo/glass_wool')

  // A crook strips the fibres from a jungle leaf, one leaf in two.
  event.custom({
    type: 'exnihilosequentia:harvest',
    input: { item: 'minecraft:jungle_leaves' },
    results: [{ item: 'odd:plant_fibre', count: 1, chance: 0.5 }]
  }).id('odd:nihilo/plant_fibre')

  // A fired crucible over a heat source melts sticky resin into a fluid. One
  // resin from the latex line fills a quarter of a bucket.
  event.custom({
    type: 'exnihilosequentia:melting',
    crucibleType: 'fired',
    input: { item: 'gtceu:sticky_resin' },
    fluidResult: { fluid: 'odd:molten_resin', amount: 250 }
  }).id('odd:nihilo/molten_resin')

  // A barrel with sea water at the bottom and lava on top sets into a crust
  // of salt.
  event.custom({
    type: 'exnihilosequentia:solidifying',
    fluidInTank: { fluid: 'exnihilosequentia:sea_water', amount: 1000 },
    fluidOnTop: { fluid: 'minecraft:lava', amount: 1000 },
    result: { item: 'odd:salt_crust', count: 1 }
  }).id('odd:nihilo/salt_crust')
})
