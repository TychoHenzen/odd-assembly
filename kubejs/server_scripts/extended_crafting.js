// Extended Crafting (docs/ROADMAP.md, section 7.2).
ServerEvents.recipes(event => {
  // The mod puts nether stars into every auto table, and nobody fights the Wither at MV.
  // The circuit of the tier takes their place in the two tables that milestone 1 uses.
  const autoTable = (tier, circuit) => event.shaped(`extendedcrafting:${tier}_auto_table`,
    ['BSB', 'CTC', 'BSB'], {
      B: 'extendedcrafting:black_iron_ingot',
      S: 'extendedcrafting:redstone_component',
      C: circuit,
      T: `extendedcrafting:${tier}_table`
    }).id(`extendedcrafting:${tier}_auto_table`)
  autoTable('basic', '#gtceu:circuits/lv')
  autoTable('advanced', '#gtceu:circuits/mv')

  // The 5x5 table belongs to MV, so aluminium takes the place of the mod's gold block.
  event.shaped('extendedcrafting:advanced_table', ['BAB', 'CIC', 'BSB'], {
    A: 'extendedcrafting:advanced_catalyst',
    B: 'extendedcrafting:advanced_component',
    C: ['extendedcrafting:basic_table', 'extendedcrafting:basic_auto_table'],
    I: '#forge:storage_blocks/aluminium',
    S: 'extendedcrafting:black_iron_slate'
  }).id('extendedcrafting:advanced_table')

  // The wiring harness is the middle of every machine core field, so a factory needs one for
  // each four MV machines. Its 25 cells are more than a pattern provider's nine, so it runs on
  // an advanced auto table or on Applied Extended Crafting's assembler.
  const big = (name, output, pattern, key, tier = 2) => event.custom({
    type: 'extendedcrafting:shaped_table',
    tier: tier,
    pattern: pattern,
    key: key,
    result: output
  }).id(`odd:extended_crafting/${name}`)
  big('wiring_harness', { item: 'odd:wiring_harness' }, ['CRCRC', 'RLSLR', 'CSMSC', 'RLSLR', 'CRCRC'], {
    C: { item: 'gtceu:copper_single_cable' },
    R: { tag: 'forge:plates/rubber' },
    L: { tag: 'gtceu:circuits/lv' },
    S: { tag: 'forge:small_springs/copper' },
    M: { item: 'odd:mv_mechanism' }
  })

  // The last part of the MV tier takes one thing from every odd system. Each room of Compact
  // Machines uses one up as its catalyst.
  big('pocket_anchor', { item: 'odd:pocket_anchor', count: 4 }, ['FQVQT', 'QJSJQ', 'VWEWV', 'QJSJQ', 'RQVQL'], {
    F: { item: 'odd:forge_core' },
    T: { item: 'odd:thermal_core' },
    R: { item: 'odd:reaction_core' },
    L: { item: 'odd:logic_core' },
    Q: { item: 'ae2:charged_certus_quartz_crystal' },
    V: { item: 'odd:heart_valve' },
    J: { item: 'odd:doped_junction' },
    W: { item: 'odd:developed_wafer' },
    // Not the MV field generator, because its superconductor needs an HV blast furnace.
    E: { item: 'gtceu:mv_emitter' },
    S: { item: 'gtceu:mv_sensor' }
  })

  event.remove({ output: 'gtceu:assembly_line' })
  big('ev_assembly_line', { item: 'gtceu:assembly_line' },
    ['CCCCCCC', 'CMVVMCC', 'CVEERVC', 'CVRRVSC', 'CVEERVC', 'CMVVMCC', 'CCCCCCC'], {
      C: { item: 'gtceu:ev_machine_casing' },
      M: { item: 'gtceu:ev_electric_motor' },
      V: { item: 'gtceu:ev_circuit' },
      E: { item: 'gtceu:ev_emitter' },
      R: { item: 'gtceu:ev_robot_arm' },
      S: { item: 'gtceu:ev_sensor' }
    }, 3)

  event.remove({ output: 'gtceu:cleanroom' })
  big('ev_cleanroom', { item: 'gtceu:cleanroom' },
    ['CCCCCCC', 'CMVPMCC', 'CVPMPVC', 'CPMTPMC', 'CVPMPVC', 'CMVPMCC', 'CCCCCCC'], {
      C: { item: 'gtceu:ev_machine_casing' },
      M: { item: 'gtceu:ev_electric_motor' },
      V: { item: 'gtceu:ev_circuit' },
      P: { item: 'gtceu:epoxy_printed_circuit_board' },
      T: { item: 'botania:terrasteel_ingot' }
    }, 3)
})
