// Compressed versions of the Ex Nihilo blocks that the sieve accepts. AllTheCompressed
// covers the vanilla blocks and has no hook for more. Only the first level exists,
// because no recipe uses a higher one. The models in kubejs/assets/odd put
// AllTheCompressed's frame over the texture of the original block.
StartupEvents.registry('block', event => {
  const compressed = (name, displayName) => event
    .create(`odd:compressed_${name}`)
    .displayName(displayName)
    .soundType('gravel')
    .mapColor('stone')
    .hardness(1.5)
    .resistance(1.5) // check_pack: tags
    .tagBlock('minecraft:mineable/shovel') // check_pack: end
    .model(`odd:block/compressed/${name}`)

  compressed('dust', 'Compressed Dust')
  compressed('crushed_andesite', 'Compressed Crushed Andesite')
  compressed('crushed_diorite', 'Compressed Crushed Diorite')
  compressed('crushed_granite', 'Compressed Crushed Granite')
  compressed('crushed_netherrack', 'Compressed Crushed Netherrack')
  compressed('crushed_end_stone', 'Compressed Crushed End Stone')
})
