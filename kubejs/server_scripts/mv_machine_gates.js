// GregTech processing routes that supply the MV phenolic circuit-board line.
ServerEvents.recipes(event => {
  event.recipes.gtceu.brewery('odd:brewery_mash')
    .itemInputs('minecraft:oak_log')
    .inputFluids('minecraft:water 100')
    .outputFluids('odd:brewery_mash 100')
    .duration(200)
    .EUt(16)

  event.recipes.gtceu.fermenter('odd:fermented_mash')
    .inputFluids('odd:brewery_mash 100')
    .outputFluids('odd:fermented_mash 100')
    .duration(200)
    .EUt(16)

  event.recipes.gtceu.gas_collector('odd:collected_air')
    .itemInputs('gtceu:fluid_filter')
    .outputFluids('odd:collected_air 100')
    .duration(200)
    .EUt(16)

  event.recipes.gtceu.air_scrubber('odd:scrubbed_air')
    .itemInputs('gtceu:charcoal_dust')
    .inputFluids('odd:collected_air 100')
    .outputFluids('odd:scrubbed_air 100')
    .duration(200)
    .EUt(16)
})
