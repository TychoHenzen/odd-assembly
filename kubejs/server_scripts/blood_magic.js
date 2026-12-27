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

  // Every phenolic board takes blood. A blank slate costs 1000 life essence,
  // and the assembler presses one slate into two bare boards, twice what
  // GregTech's own recipe makes from wood pulp and glue. The sawdust has to
  // be smoked first (stations.js). The bare board comes from no other recipe,
  // so no hand route is left.
  // ASSUMPTION: no circuit configuration, so the recipe needs only what the
  // issue lists.
  event.remove({ output: 'gtceu:phenolic_circuit_board' })
  event.recipes.gtceu.assembler('odd:phenolic_board')
    .itemInputs('2x odd:smoked_sawdust', 'bloodmagic:blankslate')
    .inputFluids('gtceu:glue 100', 'odd:molten_resin 100')
    .itemOutputs('2x gtceu:phenolic_circuit_board')
    .duration(300)
    .EUt(30)
  // Every plastic grade keeps its chemistry and reactor choices, but takes one reinforced
  // slate and makes two bare boards from twice GregTech's other inputs.
  event.remove({ output: 'gtceu:plastic_circuit_board' })
  const plasticPlates = ['polyethylene', 'polyvinyl_chloride', 'polybenzimidazole', 'polytetrafluoroethylene']
  plasticPlates.forEach(plastic => {
    ;['chemical_reactor', 'large_chemical_reactor'].forEach(machine => {
      event.recipes.gtceu[machine](`odd:plastic_board_${plastic}_${machine}`)
        .itemInputs(`2x #forge:plates/${plastic}`, '8x #forge:foils/copper', 'bloodmagic:reinforcedslate')
        .inputFluids('#forge:sulfuric_acid 500')
        .itemOutputs('2x gtceu:plastic_circuit_board')
        .duration(500)
        .EUt(30)
    })
  })
  // The printed board takes GregTech's own amounts and no slate, and two
  // tufts of glass wool from a hammer (nihilo.js) for the fibre. Removing
  // every recipe for it leaves one etching recipe for each etchant and
  // reactor, so the amounts stay in one place.
  event.remove({ output: 'gtceu:phenolic_printed_circuit_board' })
  const etchants = { iron_iii_chloride: 100, sodium_persulfate: 200 }
  Object.keys(etchants).forEach(fluid => {
    ;['chemical_reactor', 'large_chemical_reactor'].forEach(machine => {
      event.recipes.gtceu[machine](`odd:phenolic_printed_circuit_board_${fluid}`)
        .itemInputs('gtceu:phenolic_circuit_board', '4x #forge:foils/silver',
          '2x odd:glass_wool')
        .inputFluids(`gtceu:${fluid} ${etchants[fluid]}`)
        .itemOutputs('gtceu:phenolic_printed_circuit_board')
        .duration(300)
        .EUt(30)
    })
  })

  // A heart valve is a rubber ring that a blood altar brought to life. Every MV pump beats
  // with two of them. A tier 1 altar is enough.
  event.custom({
    type: 'bloodmagic:altar',
    input: { tag: 'forge:rings/rubber' },
    output: { item: 'odd:heart_valve' },
    upgradeLevel: 0,
    altarSyphon: 500,
    consumptionRate: 10,
    drainRate: 5
  }).id('odd:blood_magic/heart_valve')
  ;['rubber', 'silicone_rubber', 'styrene_butadiene_rubber'].forEach(rubber => {
    event.remove({ id: `gtceu:shaped/electric_pump_mv_${rubber}` })
    event.remove({ id: `gtceu:assembler/electric_pump_mv_${rubber}` })
  })
  // A pump seals with plant fibre, which only a crook gives (nihilo.js). The
  // fibre packs the gland in place of a screw.
  event.shaped('gtceu:mv_electric_pump', ['SXV', 'dPw', 'VMC'], {
    S: 'odd:plant_fibre',
    X: '#forge:rotors/bronze',
    V: 'odd:heart_valve',
    P: 'gtceu:steel_normal_fluid_pipe',
    M: 'gtceu:mv_electric_motor',
    C: 'gtceu:copper_single_cable',
    d: '#gtceu:tools/crafting_screwdrivers',
    w: '#gtceu:tools/crafting_wrenches'
  }).id('odd:blood_magic/mv_electric_pump')
  event.recipes.gtceu.assembler('odd:mv_electric_pump')
    .itemInputs('gtceu:copper_single_cable', 'gtceu:steel_normal_fluid_pipe', '#forge:screws/bronze',
      '#forge:rotors/bronze', '2x odd:heart_valve', 'gtceu:mv_electric_motor',
      '2x odd:plant_fibre')
    .itemOutputs('gtceu:mv_electric_pump')
    .duration(100)
    .EUt(30)
  // Machines that stir and split fluids take pumps where GregTech has plain motors. A pump
  // contains a motor, so taking the machine apart still never gives more than went in.
  ;['chemical_reactor', 'mixer', 'centrifuge', 'ore_washer', 'chemical_bath'].forEach(machine => {
    // check_pack: ignore
    event.replaceInput({ id: `gtceu:shaped/mv_${machine}` }, 'gtceu:mv_electric_motor', 'gtceu:mv_electric_pump')
    // check_pack: end
  })
})
