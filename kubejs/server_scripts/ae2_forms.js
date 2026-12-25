// AE2's charger, its crafts in water and the entropy manipulator are gates
// (docs/ROADMAP.md, section 7.12). Each makes a part that the network takes by
// the dozen, and no other recipe makes it. ae2.js has the processors and the
// controller that take the parts.
// AE2 writes a block as { id: 'x' }, which check_pack reads as a recipe ID.
const entropyBlock = id => ({ block: { id: id } })

ServerEvents.recipes(event => {
  // The charger fills a redstone dust with charge. Every processor takes one
  // piece of charged redstone as its filling. Charged certus stays with
  // lightning and the polarizer (ae2.js), so the charger gates something else.
  event.custom({
    type: 'ae2:charger',
    ingredient: { tag: 'forge:dusts/redstone' },
    result: { item: 'appflux:charged_redstone' }
  }).id('odd:charger/charged_redstone')
  // The reaction chamber charges 64 redstone crystals in one go.
  event.remove({ id: 'advanced_ae:chargedredstone' })

  // Fluix grows only in water, where a charged certus, a redstone and a
  // nether quartz turn into two crystals. The controller, the drive and every
  // core of a provider or an interface take fluix. Create's mixer and the
  // reaction chamber made it without the water.
  event.remove({ id: 'create:mixing/compat/ae2/fluix_crystal' })
  event.remove({ id: 'advanced_ae:fluixcrystals' })
  event.remove({ id: 'advanced_ae:fluixcrystalfromdust' })

  // The entropy manipulator heats a block of sky stone into smooth sky stone,
  // and a furnace no longer does. The controller takes twelve smooth blocks.
  // Heating works as a right click, so a turtle can do it.
  event.remove({ id: 'ae2:smelting/smooth_sky_stone_block' })
  event.custom({
    type: 'ae2:entropy',
    mode: 'heat',
    input: entropyBlock('ae2:sky_stone_block'),
    output: entropyBlock('ae2:smooth_sky_stone_block')
  }).id('odd:entropy/smooth_sky_stone')
  // Cooling a block of grass into dirt made dirt without a compost barrel
  // (nihilo.js).
  event.remove({ id: 'ae2:entropy/cool/grass_block_dirt' })
})
