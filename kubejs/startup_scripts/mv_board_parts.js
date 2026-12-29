// Parts and fluids for the MV phenolic board line.
StartupEvents.registry('item', event => {
  event.create('odd:phenolic_board_fibre')
    .displayName('Fibre-Pressed Phenolic Blank')
    // check_pack: ignore
    .texture('gtceu:item/phenolic_circuit_board')
    // check_pack: end
  event.create('odd:phenolic_board_bonded')
    .displayName('Resin-Bonded Phenolic Blank')
    // check_pack: ignore
    .texture('gtceu:item/phenolic_circuit_board')
    // check_pack: end
  event.create('odd:phenolic_board_fermented')
    .displayName('Fermented Phenolic Blank')
    // check_pack: ignore
    .texture('gtceu:item/phenolic_circuit_board')
    // check_pack: end
})

StartupEvents.registry('fluid', event => {
  event.create('odd:brewery_mash')
    .displayName('Brewery Mash')
    .thickTexture(0x8B6B35)
    .bucketColor(0x8B6B35)
  event.create('odd:fermented_mash')
    .displayName('Fermented Mash')
    .thickTexture(0x76613A)
    .bucketColor(0x76613A)
  event.create('odd:collected_air')
    .displayName('Collected Air')
    .thinTexture(0xB9D8E8)
    .bucketColor(0xB9D8E8)
  event.create('odd:scrubbed_air')
    .displayName('Scrubbed Air')
    .thinTexture(0xD5F0F0)
    .bucketColor(0xD5F0F0)
})
