// Latex and rubber (docs/ROADMAP.md, section 6). A tap on a jungle log fills the bucket
// that hangs under it with latex. In an Ex Nihilo barrel, tiny sulfur dust sets the latex
// into a block, and the block gives raw rubber and sticky resin.
const LATEX_TICKS = 2400

ServerEvents.recipes(event => {
  // The mod's own recipes tap logs of absent mods, and crying obsidian for water.
  event.remove({ type: 'treetap:tap_extract' })
  event.custom({
    type: 'treetap:tap_extract',
    log: { item: 'minecraft:jungle_log' },
    // In ticks. One tap fills a bucket in two minutes.
    processing_time: LATEX_TICKS,
    harvest_item: { item: 'minecraft:bucket' },
    collect_bucket: false,
    result: { item: 'odd:latex_bucket' },
    display_fluid: { fluid: 'odd:latex' },
    fluid_color: '#f4efdc'
  }).id('odd:latex/tap_jungle_log')

  event.custom({
    type: 'exnihilosequentia:precipitate',
    fluid: { fluid: 'odd:latex', amount: 1000 },
    input: { item: 'gtceu:tiny_sulfur_dust' },
    result: { item: 'odd:latex_block', count: 1 }
  }).id('odd:latex/set_into_block')

  // Raw rubber. The furnace wastes most of the latex. Every way through an extractor gives
  // the same amount, so nobody gains by turning the block into resin first.
  event.smelting('3x gtceu:raw_rubber_dust', 'odd:latex_block').id('odd:latex/raw_rubber_by_hand')
  event.recipes.gtceu.extractor('odd:raw_rubber_from_latex')
    .itemInputs('odd:latex_block')
    .itemOutputs('8x gtceu:raw_rubber_dust')
    .duration(300)
    .EUt(2)

  // Sticky resin for resistors, resin circuit boards and tape. GregTech takes it from
  // rubber trees, which the pack does not have.
  event.shapeless('4x gtceu:sticky_resin', ['odd:latex_block']).id('odd:latex/sticky_resin')
  event.remove({ id: 'gtceu:extractor/raw_rubber_from_resin' })
  event.recipes.gtceu.extractor('odd:raw_rubber_from_resin')
    .itemInputs('gtceu:sticky_resin')
    .itemOutputs('2x gtceu:raw_rubber_dust')
    .duration(75)
    .EUt(2)

  // Create makes slime balls from flour and dye. They must not replace the latex.
  event.remove({ id: 'gtceu:extractor/raw_rubber_from_slime' })
  event.remove({ id: 'gtceu:smelting/sticky_resin_from_slime' })
})

// A click with an empty bucket takes the latex. The mod would throw the full bucket into
// the world, where it can fall into the void, and turtle.suck() cannot pick it up there,
// because it only looks into the bucket under the tap. So this puts the full bucket into
// the inventory of the player or the turtle.
BlockEvents.rightClicked('treetap:sap_collector', event => {
  const collector = event.block.entity
  if (event.item.id !== 'minecraft:bucket' || !collector.currentRecipe) return
  if (collector.progress < collector.currentRecipe.processingTime) return
  collector.progress = 0
  collector.setChanged()
  if (!event.player.isCreative()) event.item.shrink(1)
  event.player.give('odd:latex_bucket')
  event.player.swing(event.hand, true)
  event.success()
})

// turtle.place() only clicks a block that is in this tag. With it a turtle pours the
// latex into a barrel instead of beside it.
ServerEvents.tags('block', event => {
  // check_pack: tags
  const clickable = 'computercraft:turtle_can_use' // check_pack: end
  event.add(clickable, /exnihilosequentia:.*_barrel/)
})
