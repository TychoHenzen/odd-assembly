// Extended Crafting (docs/ROADMAP.md, section 7.2).
function oddExtendedBaseTables(event) {
  // The mod puts nether stars into auto tables, but MV does not fight Withers.
  // Replace them with the tier circuit in the two milestone 1 tables.
  const autoTable = (tier, circuit) => event.shaped(`extendedcrafting:${tier}_auto_table`,
    ['BSB', 'CTC', 'BSB'], {
      B: 'extendedcrafting:black_iron_ingot',
      S: 'extendedcrafting:redstone_component',
      C: circuit,
      T: `extendedcrafting:${tier}_table`
    }).id(`extendedcrafting:${tier}_auto_table`)
  autoTable('basic', '#gtceu:circuits/lv')
  autoTable('advanced', '#gtceu:circuits/mv')
  // The MV 5x5 table uses aluminium instead of the gold block.
  event.shaped('extendedcrafting:advanced_table', ['BAB', 'CIC', 'BSB'], {
    A: 'extendedcrafting:advanced_catalyst',
    B: 'extendedcrafting:advanced_component',
    C: ['extendedcrafting:basic_table', 'extendedcrafting:basic_auto_table'],
    I: '#forge:storage_blocks/aluminium',
    S: 'extendedcrafting:black_iron_slate'
  }).id('extendedcrafting:advanced_table')
}

function oddExtendedTableWriter(event) {
  return function big(name, layout, tier) {
    const recipe = {
      type: 'extendedcrafting:shaped_table', tier: tier,
      pattern: layout.pattern, key: layout.key,
      result: layout.output
    }
    return event.custom(recipe).id(`odd:extended_crafting/${name}`)
  }
}

function oddExtendedWiring(event) {
  const big = oddExtendedTableWriter(event)
  big('wiring_harness', { output: { item: 'odd:wiring_harness' },
    pattern: ['CRCRC', 'RLSLR', 'CSMSC', 'RLSLR', 'CRCRC'], key: {
    C: { item: 'gtceu:copper_single_cable' },
    R: { tag: 'forge:plates/rubber' },
    L: { tag: 'gtceu:circuits/lv' },
    S: { tag: 'forge:small_springs/copper' },
    M: { item: 'odd:mv_mechanism' }
  } }, 2)
}

function oddExtendedPocket(event) {
  const big = oddExtendedTableWriter(event)
  big('pocket_anchor', { output: { item: 'odd:pocket_anchor', count: 4 },
    pattern: ['FQVQT', 'QJSJQ', 'VWEWV', 'QJSJQ', 'RQVQL'], key: {
    F: { item: 'odd:forge_core' }, T: { item: 'odd:thermal_core' },
    R: { item: 'odd:reaction_core' }, L: { item: 'odd:logic_core' },
    Q: { item: 'ae2:charged_certus_quartz_crystal' },
    V: { item: 'odd:heart_valve' },
    J: { item: 'odd:doped_junction' },
    W: { item: 'odd:developed_wafer' },
    // The MV field generator would require an HV blast furnace.
    E: { item: 'gtceu:mv_emitter' },
    S: { item: 'gtceu:mv_sensor' }
  } }, 2)
}

function oddExtendedAssembly(event) {
  const big = oddExtendedTableWriter(event)
  event.remove({ output: 'gtceu:assembly_line' })
  big('ev_assembly_line', { output: { item: 'gtceu:assembly_line' },
    pattern: ['CCCCCCC', 'CMVVMCC', 'CVEERVC', 'CVRRVSC',
      'CVEERVC', 'CMVVMCC', 'CCCCCCC'
    ], key: {
      C: { item: 'gtceu:ev_machine_casing' },
      M: { item: 'gtceu:ev_electric_motor' },
      V: { tag: 'gtceu:circuits/ev' },
      E: { item: 'gtceu:ev_emitter' },
      R: { item: 'gtceu:ev_robot_arm' },
      S: { item: 'gtceu:ev_sensor' }
    } }, 3)
}

function oddExtendedCleanroom(event) {
  const big = oddExtendedTableWriter(event)
  event.remove({ output: 'gtceu:cleanroom' })
  big('ev_cleanroom', { output: { item: 'gtceu:cleanroom' },
    pattern: ['CCCCCCC', 'CMVPMCC', 'CVPMPVC', 'CPMTPMC',
      'CVPMPVC', 'CMVPMCC', 'CCCCCCC'
    ], key: {
      C: { item: 'gtceu:ev_machine_casing' },
      M: { item: 'gtceu:ev_electric_motor' },
      V: { tag: 'gtceu:circuits/ev' },
      P: { item: 'gtceu:epoxy_printed_circuit_board' },
      T: { item: 'botania:terrasteel_ingot' }
    } }, 3)
}

ServerEvents.recipes(event => {
  [oddExtendedBaseTables, oddExtendedWiring, oddExtendedPocket,
    oddExtendedAssembly, oddExtendedCleanroom]
    .forEach(register => register(event))
})
