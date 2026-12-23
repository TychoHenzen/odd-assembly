// Blood Magic (docs/ROADMAP.md, section 7.6).
ServerEvents.recipes(event => {
  // The Well of Suffering needs four dusk runes. The mod makes the dusk tool in a tier 4
  // altar, which needs bloodstone, and bloodstone comes from dungeons that no player can
  // enter at MV. Here a tier 3 altar makes the tool, like the four other tools.
  event.remove({ id: 'bloodmagic:altar/dusk_tool' })
  event.custom({
    type: 'bloodmagic:altar',
    input: { tag: 'forge:storage_blocks/coal' },
    output: { item: 'bloodmagic:duskscribetool' },
    // Counted from 0, so 2 is a tier 3 altar.
    upgradeLevel: 2,
    altarSyphon: 2000,
    consumptionRate: 20,
    drainRate: 10
  }).id('odd:blood_magic/dusk_tool')
})
