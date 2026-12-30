ServerEvents.recipes(event => {
  event.remove({
    id: 'gtceu:electromagnetic_separator/separate_magnetite_pure_dust_to_dust'
  })
  event.recipes.gtceu.electromagnetic_separator('odd:separated_magnetite')
    .itemInputs('gtceu:magnetite_dust')
    .itemOutputs('odd:separated_magnetite')
    .duration(200)
    .EUt(24)

  event.remove({
    id: 'gtceu:electrolyzer/decomposition_electrolyzing_silicon_dioxide'
  })
  event.recipes.gtceu.electrolyzer('odd:electrolyzed_silicon')
    .itemInputs('3x #forge:dusts/silicon_dioxide')
    .itemOutputs('gtceu:silicon_dust', 'odd:electrolyzed_silicon')
    .duration(60)
    .EUt(30)
})
