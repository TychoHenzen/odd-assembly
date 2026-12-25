// Ex Nihilo's tools and the falling anvil (docs/ROADMAP.md, section 7.11).
// The anvil's recipe is in lychee.js, and the parts go into other recipes.
ServerEvents.recipes(event => {
  // Dirt comes from a compost barrel and from nothing else. Sifting coarse
  // dirt gives back more dirt than it takes, and a macerator turns bio chaff
  // into dirt, which are two ways around the barrel.
  event.remove({ id: 'exnihilosequentia:sifting/ens_dirt' })
  event.remove({ id: 'gtceu:macerator/dirt_from_bio_chaff' })

  // A hammer cracks a block of glass into four tufts of wool. Nothing else
  // crushes glass. An Ex Nihilo ingredient is written as { item: 'id' }.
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
