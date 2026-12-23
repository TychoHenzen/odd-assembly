// Latex from tapped jungle trees and the block it sets into. server_scripts/latex.js
// holds the recipes.
StartupEvents.registry('fluid', event => {
  event.create('odd:latex')
    .displayName('Latex')
    .thickTexture(0xF4EFDC)
    .bucketColor(0xF4EFDC)
})

StartupEvents.registry('block', event => {
  event.create('odd:latex_block')
    .displayName('Block of Latex')
    .soundType('slime_block')
    .mapColor('quartz')
    .hardness(0.8)
    .resistance(0.8)
    // check_pack: ignore
    .textureAll('minecraft:block/quartz_block_bottom')
    // check_pack: end
    // check_pack: tags
    .tagBlock('minecraft:mineable/shovel')
  // check_pack: end
})
