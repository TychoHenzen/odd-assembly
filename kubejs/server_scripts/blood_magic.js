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

  // The dusk ritual diviner sets all 36 stones of the Well of Suffering at once. The mod
  // asks for demonic slates, which need a tier 4 altar. Imbued slates come from the same
  // tier 3 altar as the dusk tool, so the diviner skips no tier.
  event.shaped('bloodmagic:ritualdivinerdusk', [' S ', 'TDT', ' S '], {
    S: 'bloodmagic:infusedslate',
    T: 'bloodmagic:duskscribetool',
    D: 'bloodmagic:ritualdiviner'
  }).id('bloodmagic:ritual_diviner_1')

  // Every phenolic board takes blood. A blank slate costs 1000 life essence. A slate by hand
  // makes one board, and a slate in a chemical reactor makes two.
  event.remove({ output: 'gtceu:phenolic_printed_circuit_board' })
  event.shaped('gtceu:phenolic_printed_circuit_board', ['WWW', 'WBW', 'WSW'], {
    W: 'gtceu:silver_single_wire',
    B: 'gtceu:phenolic_circuit_board',
    S: 'bloodmagic:blankslate'
  }).id('odd:blood_magic/phenolic_printed_circuit_board')
  const etchants = { iron_iii_chloride: 200, sodium_persulfate: 400 }
  Object.keys(etchants).forEach(fluid => {
    ;['chemical_reactor', 'large_chemical_reactor'].forEach(machine => {
      event.recipes.gtceu[machine](`odd:phenolic_printed_circuit_board_${fluid}`)
        .itemInputs('2x gtceu:phenolic_circuit_board', '8x #forge:foils/silver', 'bloodmagic:blankslate')
        .inputFluids(`gtceu:${fluid} ${etchants[fluid]}`)
        .itemOutputs('2x gtceu:phenolic_printed_circuit_board')
        .duration(600)
        .EUt(30)
    })
  })
})
