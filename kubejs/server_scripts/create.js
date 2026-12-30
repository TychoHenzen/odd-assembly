// Create (docs/ROADMAP.md, section 7.4). Power only flows from GregTech into Create, so
// nothing here turns rotation into electricity. The electric motor keeps its recipe. The
// stress that Create's own power sources give is in defaultconfigs/create-server.toml.
ServerEvents.recipes(event => {
  event.remove({ id: 'createaddition:mechanical_crafting/alternator' })

  // The Tesla coil takes a magnetic steel rod in place of its andesite alloy.
  // Before HV only lightning (and the coil itself) makes that rod, so the
  // first coil costs a storm. That also puts the coil's recipe for charged
  // certus quartz behind the storm. Everything else in the mod's recipe stays.
  event.remove({ id: 'createaddition:mechanical_crafting/tesla_coil' })
  event.custom({
    type: 'create:mechanical_crafting',
    pattern: ['SSS', ' A ', 'CBC', 'PEP'],
    key: {
      A: { item: 'gtceu:magnetic_steel_rod' },
      C: { item: 'createaddition:capacitor' },
      P: { tag: 'forge:plates/brass' },
      B: { item: 'create:brass_casing' },
      S: { item: 'createaddition:copper_spool' },
      E: { item: 'create:electron_tube' }
    },
    result: { item: 'createaddition:tesla_coil' }
  }).id('createaddition:mechanical_crafting/tesla_coil')

  // The vault is the pack's big chest of the steam age (section 10). A silo is an upright
  // vault, and one crafts into the other, so both cost the same.
  const barrel = '#forge:barrels/wooden'
  const bronze = '#forge:plates/bronze'
  event.shaped('create:item_vault', ['B', 'C', 'B'], { B: bronze, C: barrel })
    .id('create:crafting/kinetics/item_vault')
  event.shaped('create_connected:item_silo', ['BCB'], { B: bronze, C: barrel })
    .id('create_connected:crafting/kinetics/item_silo')

  // Turtles need a precision mechanism in place of one ingot. CC: Tweaked's own recipe type
  // keeps the ID and the label of the computer. An advanced turtle also crafts from a
  // normal one, which has paid for its mechanism.
  const turtle = (kind, metal) => {
    event.remove({ id: `computercraft:turtle_${kind}` })
    event.custom({
      type: 'computercraft:turtle',
      category: 'redstone',
      pattern: ['#P#', '#C#', '#I#'],
      key: {
        '#': { tag: `forge:ingots/${metal}` },
        P: { item: 'create:precision_mechanism' },
        C: { item: `computercraft:computer_${kind}` },
        I: { tag: 'forge:chests/wooden' }
      },
      result: { item: `computercraft:turtle_${kind}` }
    }).id(`odd:create/turtle_${kind}`)
  }
  turtle('normal', 'iron')
  turtle('advanced', 'gold')

  event.custom({
    type: 'create:crushing',
    ingredients: [{ item: 'minecraft:iron_ingot' }],
    processingTime: 100,
    results: [{ item: 'odd:mv_grit' }]
  }).id('odd:create/mv_grit_crushing')
  event.custom({
    type: 'create:milling',
    ingredients: [{ item: 'create:andesite_alloy' }],
    processingTime: 100,
    results: [{ item: 'odd:mv_grit' }]
  }).id('odd:create/mv_grit_milling')
  event.custom({
    type: 'create:compacting',
    ingredients: [{ item: 'odd:mv_grit' }, { item: 'odd:mv_grit' }],
    results: [{ item: 'odd:mv_compacted_core' }]
  }).id('odd:create/mv_compacted_core')
  event.custom({
    type: 'create:pressing',
    ingredients: [{ item: 'odd:mv_compacted_core' }],
    results: [{ item: 'odd:mv_pressed_core' }]
  }).id('odd:create/mv_pressed_core')
  event.custom({
    type: 'create:mixing',
    ingredients: [
      { item: 'odd:mv_pressed_core' },
      { item: 'gtceu:steel_dust' }
    ],
    results: [{ item: 'odd:mv_blended_core', count: 4 }]
  }).id('odd:create/mv_blended_core')

  // One mechanism per voltage tier, made on a line of deployers with a press
  // at its end. A later tier sends the part around the line more often.
  // GregTech has no stainless steel small spring, so HV takes the steel one.
  const mechanism = (tier, metal, spring, cable, loops) => {
    const incomplete = { item: `odd:incomplete_${tier}_mechanism` }
    const step = (recipeType, held) => ({
      'type': recipeType, ingredients: [incomplete].concat(held),
      results: [incomplete] })
    // check_pack: types
    const [deploying, pressing] = ['create:deploying', 'create:pressing']
    // check_pack: end
    const sequence = [step(deploying, [{ tag: `forge:small_gears/${metal}` }]),
      step(deploying, [{ tag: `forge:small_springs/${spring}` }]),
      step(deploying, [{ item: `gtceu:${cable}_single_cable` }])
    ]
    if (tier === 'mv') {
      sequence.push(step(deploying, [{ item: 'odd:mv_blended_core' }]))
    }
    sequence.push(step(pressing, []))
    event.custom({
      type: 'create:sequenced_assembly',
      ingredient: { tag: `forge:plates/${metal}` },
      transitionalItem: incomplete,
      sequence: sequence,
      results: [{ item: `odd:${tier}_mechanism` }],
      loops: loops
    }).id(`odd:create/${tier}_mechanism`)
  }
  mechanism('lv', 'steel', 'steel', 'tin', 1)
  mechanism('mv', 'aluminium', 'aluminium', 'copper', 2)
  mechanism('hv', 'stainless_steel', 'steel', 'gold', 3)
  mechanism('ev', 'titanium', 'platinum', 'platinum', 4)

  // Vacuum tubes only come from a line of deployers, so a player builds the first one at the
  // end of the steam age. Each LV circuit takes two tubes. One pass makes two, which is what
  // GregTech's assembler gave.
  event.remove({ output: 'gtceu:vacuum_tube', mod: 'gtceu' })
  const tube = { item: 'odd:incomplete_vacuum_tube' }
  const tubeStep = held => ({ type: 'create:deploying', ingredients: [tube, held], results: [tube] })
  event.custom({
    type: 'create:sequenced_assembly',
    ingredient: { item: 'gtceu:glass_tube' },
    transitionalItem: tube,
    sequence: [
      tubeStep({ tag: 'forge:bolts/steel' }),
      tubeStep({ item: 'gtceu:copper_single_wire' }),
      tubeStep({ item: 'gtceu:copper_single_wire' }),
      { type: 'create:pressing', ingredients: [tube], results: [tube] }
    ],
    results: [{ item: 'gtceu:vacuum_tube', count: 2 }],
    loops: 1
  }).id('odd:create/vacuum_tube')

  // Robot arms and conveyor modules. The mechanism takes the place of one cable. It holds
  // at least one cable itself, so GregTech's recycling never returns more than went in.
  const RUBBERS = ['rubber', 'silicone_rubber', 'styrene_butadiene_rubber']
  const movingParts = (tier, rod, cable) => {
    const part = `odd:${tier}_mechanism`
    const wire = `gtceu:${cable}_single_cable`
    const motor = `gtceu:${tier}_electric_motor`
    const piston = `gtceu:${tier}_electric_piston`
    const circuit = `#gtceu:circuits/${tier}`
    const arm = `gtceu:${tier}_robot_arm`
    const conveyor = `gtceu:${tier}_conveyor_module`

    event.remove({ id: `gtceu:shaped/robot_arm_${tier}` })
    event.remove({ id: `gtceu:assembler/robot_arm_${tier}` })
    event.shaped(arm, ['CGC', 'MRM', 'PXR'], {
      C: wire, G: part, M: motor, R: `#forge:rods/${rod}`, P: piston, X: circuit
    }).id(`odd:create/${tier}_robot_arm`)
    event.recipes.gtceu.assembler(`odd:${tier}_robot_arm`)
      .itemInputs(`2x ${wire}`, part, `2x #forge:rods/${rod}`, `2x ${motor}`, piston, circuit)
      .itemOutputs(arm)
      .duration(100)
      .EUt(30)

    RUBBERS.forEach(rubber => {
      event.remove({ id: `gtceu:shaped/conveyor_module_${tier}_${rubber}` })
      event.remove({ id: `gtceu:assembler/conveyor_module_${tier}_${rubber}` })
      event.shaped(conveyor, ['RRR', 'MGM', 'RRR'], { R: `#forge:plates/${rubber}`, M: motor, G: part })
        .id(`odd:create/${tier}_conveyor_module_${rubber}`)
      event.recipes.gtceu.assembler(`odd:${tier}_conveyor_module_${rubber}`)
        .itemInputs(part, `2x ${motor}`)
        .inputFluids(`gtceu:${rubber} 864`)
        .itemOutputs(conveyor)
        .duration(100)
        .EUt(30)
    })
  }
  movingParts('lv', 'steel', 'tin')
  movingParts('mv', 'aluminium', 'copper')
  movingParts('hv', 'stainless_steel', 'gold')
  movingParts('ev', 'titanium', 'platinum')

  // The LV and MV casing lines heat one plate with lava and quench it in the
  // washing fan before it enters the crafter wall. Counting that plate, each casing still
  // takes eight plates, which is what GregTech's recycling returns.
  const casingPlate = (tier, metal) => {
    const heated = `odd:heated_${tier}_casing_plate`
    const quenched = `odd:quenched_${tier}_casing_plate`
    event.custom({
      type: 'create:filling',
      ingredients: [
        { tag: `forge:plates/${metal}` },
        { fluid: 'minecraft:lava', nbt: {}, amount: 100 }
      ],
      results: [{ item: heated }]
    }).id(`odd:create/heat_${tier}_casing_plate`)
    event.custom({
      type: 'create:splashing',
      ingredients: [{ item: heated }],
      results: [{ item: quenched }]
    }).id(`odd:create/wash_${tier}_casing_plate`)
    return { item: quenched }
  }
  const casing = tier => (count, pattern, key) => {
    event.remove({ id: `gtceu:shaped/casing_${tier}` })
    event.remove({ id: `gtceu:assembler/casing_${tier}` })
    event.custom({
      type: 'create:mechanical_crafting',
      acceptMirrored: false,
      pattern: pattern,
      key: key,
      result: { item: `gtceu:${tier}_machine_casing`, count: count }
    }).id(`odd:create/${tier}_machine_casing`)
  }
  casing('lv')(2, ['SPPPP', 'PR RP', 'P C P', 'PR RP', 'PPPPP'], {
    P: { tag: 'forge:plates/steel' },
    R: { tag: 'forge:rods/iron' },
    S: casingPlate('lv', 'steel'),
    C: { item: 'create:andesite_casing' }
  })
  // Four steel rods give way to a carbon sheet, and one aluminium plate to a
  // forged steel plate. Three casings recycle into the aluminium that went in.
  casing('mv')(3, [
    'SPPPPG', 'PPRRPP', 'PFCCFP', 'PFCCFP', 'PPRRPP', 'PPPPPP'
  ], {
    F: { item: 'odd:carbon_sheet' },
    G: { item: 'odd:forged_steel_plate' },
    P: { tag: 'forge:plates/aluminium' },
    R: { item: 'gtceu:long_steel_rod' },
    S: casingPlate('mv', 'aluminium'),
    C: { item: 'create:brass_casing' }
  })
  // HV also needs tempered rivets, which only a mixer over a superheated
  // burner makes. A casing line therefore runs a blaze burner, a mixer and a
  // crafter array together. Four casings take 32 plates, the same eight each
  // as before.
  casing('hv')(4, [
    'PPPPPPP', 'PR   RP', 'P PPP P', 'P P P P', 'P PPP P', 'PR   RP', 'PPPPPPP'
  ], {
    P: { tag: 'forge:plates/stainless_steel' },
    R: { item: 'odd:tempered_rivets' }
  })
  event.custom({
    type: 'create:mixing',
    heatRequirement: 'superheated',
    ingredients: [
      { tag: 'forge:bolts/titanium' },
      { tag: 'forge:bolts/titanium' },
      { tag: 'forge:bolts/titanium' },
      { tag: 'forge:bolts/titanium' },
      { item: 'minecraft:blaze_powder' }
    ],
    results: [{ item: 'odd:tempered_ev_casing_core' }]
  }).id('odd:create/tempered_ev_casing_core')
  event.custom({
    type: 'create:filling',
    ingredients: [
      { item: 'odd:tempered_ev_casing_core' },
      { fluid: 'minecraft:lava', nbt: {}, amount: 250 }
    ],
    results: [{ item: 'odd:filled_ev_casing_core' }]
  }).id('odd:create/fill_ev_casing_core')
  casing('ev')(4, [
    'PPPPPPPP', 'P      P', 'P R  PP ', 'P R  PP ',
    'P R  PP ', 'P R  PP ', 'P      P', 'PPPPPPPP'
  ], {
    P: { tag: 'forge:plates/titanium' },
    R: { item: 'odd:filled_ev_casing_core' }
  })

  // Superheated mixing makes one part per tier from HV on. The basin has to
  // sit over a blaze burner that burns blaze cake. Over a burner that only
  // burns fuel the recipe does nothing.
  event.custom({
    type: 'create:mixing',
    heatRequirement: 'superheated',
    ingredients: [
      { tag: 'forge:bolts/stainless_steel' },
      { tag: 'forge:bolts/stainless_steel' },
      { tag: 'forge:bolts/stainless_steel' },
      { tag: 'forge:bolts/stainless_steel' },
      { item: 'minecraft:blaze_powder' }
    ],
    results: [{ item: 'odd:tempered_rivets', count: 4 }]
  }).id('odd:create/tempered_rivets')

  // Washing GregTech's crushed ore in front of a fan. An ore washer gives the
  // same purified ore, and the fan adds the nuggets. Create already turns sand
  // into soul sand over soul fire.
  const washing = (ore, nugget) => event.custom({
    type: 'create:splashing',
    ingredients: [{ item: `gtceu:crushed_${ore}_ore` }],
    results: [
      { item: `gtceu:purified_${ore}_ore` },
      { item: nugget, count: 2, chance: 0.5 }
    ]
  }).id(`odd:create/wash_crushed_${ore}`)
  washing('iron', 'minecraft:iron_nugget')
  washing('copper', 'gtceu:copper_nugget')
  washing('gold', 'minecraft:gold_nugget')
  washing('sphalerite', 'gtceu:zinc_nugget')
  ;['tin', 'lead', 'nickel', 'silver'].forEach(
    metal => washing(metal, `gtceu:${metal}_nugget`)
  )
  event.custom({
    type: 'create:cutting',
    ingredients: [{ tag: 'forge:rods/aluminium' }],
    results: [{ item: 'odd:sawn_aluminium_rod' }]
  }).id('odd:create/sawn_aluminium_rod')

  event.custom({
    type: 'create:deploying',
    ingredients: [
      { item: 'gtceu:phenolic_circuit_board' },
      { tag: 'forge:foils/gold' }
    ],
    results: [{ item: 'odd:deployed_board' }]
  }).id('odd:create/deployed_board')

  event.custom({
    type: 'create:emptying',
    ingredients: [{ item: 'gtceu:glue_bucket' }],
    results: [
      { item: 'minecraft:bucket' },
      { item: 'odd:glue_bead' },
      { fluid: 'gtceu:glue', amount: 1000 }
    ]
  }).id('odd:create/glue_bead')

  event.custom({
    type: 'create:haunting',
    ingredients: [{ item: 'gtceu:certus_quartz_dust' }],
    results: [{ item: 'odd:haunted_silica' }]
  }).id('odd:create/haunted_silica')
})

// JEI and EMI both leave out what this tag holds.
ServerEvents.tags('item', event => {
  event.add('c:hidden_from_recipe_viewers', 'createaddition:alternator')

  // Slice & Dice lets its slicer hold every item of this tag, which Forge
  // does not have on 1.20.1. Without the tag the slicer accepts no tool at all.
  event.add('forge:tools/axes', '#minecraft:axes')
})
