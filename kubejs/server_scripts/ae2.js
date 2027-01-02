// Applied Energistics 2 and its addons (docs/ROADMAP.md, section 7.7). The idea of one
// storage cell size per voltage tier, and of making the processors in GregTech machines,
// comes from Star Technology's scripts, which are under this license:
//
// MIT License
//
// Copyright (c) 2023 trulyno
//
// Permission is hereby granted, free of charge, to any person obtaining a copy
// of this software and associated documentation files (the "Software"), to deal
// in the Software without restriction, including without limitation the rights
// to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
// copies of the Software, and to permit persons to whom the Software is
// furnished to do so, subject to the following conditions:
//
// The above copyright notice and this permission notice shall be included in all
// copies or substantial portions of the Software.
//
// THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
// IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
// FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
// AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
// LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
// OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
// SOFTWARE.

const EU_PER_TICK = { mv: 120, hv: 480, ev: 1920, iv: 7680, luv: 30720, zpm: 122880, uv: 491520, uhv: 1966080 }

// These made the parts below without GregTech, or have nothing left to do.
const AE2_REPLACED = [
  'ae2:inscriber', 'expatternprovider:ex_inscriber', 'expatternprovider:circuit_cutter',
  // These make power, and power must come from GregTech (section 3, rule 7).
  'bmaddon:blood_generator', 'ae2:vibration_chamber', 'ae2:crystal_resonance_generator',
  // It points at meteorites, which a void world does not have.
  'ae2:meteorite_compass',
  // GregTech's silicon, certus and ender pearl dust take the place of these.
  'ae2:silicon'
]
const AE2_DUPLICATES = [
  'ae2:certus_quartz_crystal', 'ae2:certus_quartz_dust', 'ae2:quartz_block', 'ae2:ender_dust'
]

ServerEvents.recipes(event => {
  AE2_REPLACED.forEach(item => event.remove({ output: item }))
  // check_pack: types
  event.remove({ type: 'ae2:inscriber' })
  event.remove({ type: 'expatternprovider:circuit_cutter' })
  // check_pack: end

  // Sky stone comes from meteorites in other packs. Here a mixer makes its dust.
  event.recipes.gtceu.mixer('odd:sky_dust')
    .itemInputs('6x gtceu:stone_dust', 'gtceu:ender_pearl_dust', '#forge:dusts/glowstone')
    .itemOutputs('4x ae2:sky_dust')
    .duration(200)
    .EUt(EU_PER_TICK.mv)
  event.recipes.gtceu.compressor('odd:sky_stone').itemInputs('ae2:sky_dust').itemOutputs('ae2:sky_stone_block').duration(200).EUt(16)
  event.recipes.gtceu.macerator('odd:sky_dust').itemInputs('ae2:sky_stone_block').itemOutputs('ae2:sky_dust').duration(200).EUt(16)
  event.recipes.gtceu.macerator('odd:fluix_dust').itemInputs('ae2:fluix_crystal').itemOutputs('ae2:fluix_dust').duration(100).EUt(16)

  // Charged certus. Lightning charges it at MV (lychee.js), and a polarizer takes over at HV.
  event.remove({ id: 'ae2:charger/charged_certus_quartz_crystal' })
  event.recipes.gtceu.polarizer('odd:charged_certus')
    .itemInputs('gtceu:certus_quartz_gem')
    .itemOutputs('ae2:charged_certus_quartz_crystal')
    .duration(100)
    .EUt(EU_PER_TICK.hv)

  // Processors. A press is made once, a forming press prints with it, and an assembler puts
  // the print on silicon.
  const press = (item, tier, material) => event.recipes.gtceu.forming_press(`odd:${item.split(':')[1]}`)
    .itemInputs('4x #forge:plates/steel', material)
    .itemOutputs(item)
    .duration(600)
    .EUt(EU_PER_TICK[tier])
  const print = (item, tier, by, material) => event.recipes.gtceu.forming_press(`odd:${item.split(':')[1]}`)
    .itemInputs(material)
    .notConsumable(by)
    .itemOutputs(item)
    .duration(200)
    .EUt(EU_PER_TICK[tier])
  const processor = (item, tier, printed, filling) => event.recipes.gtceu.assembler(`odd:${item.split(':')[1]}`)
    // Every processor takes a crust of salt as flux for the solder, which
    // only a barrel of sea water under lava makes (nihilo.js).
    .itemInputs(printed, 'ae2:printed_silicon', filling, 'odd:salt_crust')
    .inputFluids('gtceu:soldering_alloy 72')
    .itemOutputs(item)
    .duration(200)
    .EUt(EU_PER_TICK[tier])

  press('ae2:silicon_press', 'mv', '#forge:plates/silicon')
  // Every processor takes a wafer that went through the light (electronics.js), so the network
  // is the big customer of the crystal farm.
  print('ae2:printed_silicon', 'mv', 'ae2:silicon_press', 'odd:developed_wafer')
  const PROCESSORS = { logic: 'gold', engineering: 'diamond', calculation: 'certus_quartz' }
  Object.keys(PROCESSORS).forEach(kind => {
    const plate = `#forge:plates/${PROCESSORS[kind]}`
    press(`ae2:${kind}_processor_press`, 'mv', plate)
    print(`ae2:printed_${kind}_processor`, 'mv', `ae2:${kind}_processor_press`, plate)
    // The filling is charged redstone, which only the charger makes (ae2_forms.js).
    processor(`ae2:${kind}_processor`, 'mv', `ae2:printed_${kind}_processor`,
      'appflux:charged_redstone')
  })
  // The addons' processors hold their mods back until the tiers of section 7.7.
  event.remove({ id: 'appflux:charger/energy_press' })
  press('appflux:energy_processor_press', 'hv', 'appflux:charged_redstone')
  print('appflux:printed_energy_processor', 'hv', 'appflux:energy_processor_press', 'appflux:charged_redstone')
  processor('appflux:energy_processor', 'hv', 'appflux:printed_energy_processor', '#gtceu:circuits/hv')
  press('advanced_ae:quantum_processor_press', 'iv', 'advanced_ae:shattered_singularity')
  print('advanced_ae:printed_quantum_processor', 'iv', 'advanced_ae:quantum_processor_press', 'advanced_ae:quantum_alloy')
  processor('advanced_ae:quantum_processor', 'iv', 'advanced_ae:printed_quantum_processor', '#gtceu:circuits/iv')
  event.recipes.gtceu.macerator('odd:quantum_infused_dust')
    .itemInputs('advanced_ae:shattered_singularity')
    .itemOutputs('advanced_ae:quantum_infused_dust')
    .duration(200)
    .EUt(EU_PER_TICK.iv)
  press('megacells:accumulation_processor_press', 'luv', 'ae2:singularity')
  print('megacells:printed_accumulation_processor', 'luv', 'megacells:accumulation_processor_press', '#forge:ingots/sky_steel')
  processor('megacells:accumulation_processor', 'luv', 'megacells:printed_accumulation_processor', '#gtceu:circuits/luv')

  // One cell size per voltage tier. 1k and 4k both belong to MV.
  const cell = (item, tier, inputs) => {
    event.remove({ output: item })
    event.recipes.gtceu.assembler(`odd:${item.split(':')[1]}`)
      .itemInputs(inputs)
      .inputFluids('gtceu:soldering_alloy 144')
      .itemOutputs(item)
      .duration(400)
      .EUt(EU_PER_TICK[tier])
  }
  cell('ae2:cell_component_1k', 'mv',
    ['2x ae2:logic_processor', '#gtceu:circuits/lv', '4x #forge:plates/certus_quartz'])
  let smaller = 'ae2:cell_component_1k'
  const bigger = (item, tier, chip) => {
    cell(item, tier, [`3x ${smaller}`, chip, `#gtceu:circuits/${tier}`])
    smaller = item
  }
  bigger('ae2:cell_component_4k', 'mv', 'ae2:calculation_processor')
  bigger('ae2:cell_component_16k', 'hv', 'ae2:calculation_processor')
  bigger('ae2:cell_component_64k', 'ev', 'ae2:calculation_processor')
  smaller = 'ae2:cell_component_256k' // IV is finished in ae2_iv.js.
  bigger('megacells:cell_component_1m', 'luv', 'megacells:accumulation_processor')
  bigger('megacells:cell_component_4m', 'zpm', 'megacells:accumulation_processor')
  bigger('megacells:cell_component_16m', 'uv', 'megacells:accumulation_processor')
  bigger('megacells:cell_component_64m', 'uhv', 'megacells:accumulation_processor')
  // ASSUMPTION: GregTech has no recipes past UHV in this pack yet, so the last cell only
  // takes two circuits of the tier before it. The endgame milestone sets its real cost.
  cell('megacells:cell_component_256m', 'uhv',
    ['3x megacells:cell_component_64m', 'megacells:accumulation_processor', '2x #gtceu:circuits/uhv'])

  // The heart of the first network is made in the 5x5 table of Extended Crafting.
  // check_pack: recipes
  const oldRecipes = ['ae2:network/blocks/controller', 'ae2:network/blocks/storage_drive']
  // check_pack: end
  oldRecipes.forEach(id => event.remove({ id: id }))
  const table = (item, pattern, key) => {
    event.custom({ type: 'extendedcrafting:shaped_table', tier: 2, pattern: pattern, key: key, result: { item: item } })
      .id(`odd:ae2/${item.split(':')[1]}`)
  }
  const shared = {
    P: { item: 'ae2:engineering_processor' },
    F: { item: 'ae2:fluix_crystal' },
    C: { tag: 'gtceu:circuits/mv' },
    H: { item: 'gtceu:mv_machine_hull' }
  }
  table('ae2:controller', ['SSFSS', 'SPCPS', 'FCHCF', 'SPCPS', 'SSFSS'],
    Object.assign({ S: { item: 'ae2:smooth_sky_stone_block' } }, shared))
  table('ae2:drive', ['AAFAA', 'AGPGA', 'FCHCF', 'AGPGA', 'AAFAA'],
    Object.assign({ A: { tag: 'forge:plates/aluminium' }, G: { item: 'ae2:fluix_glass_cable' } }, shared))

  // A provider takes a facade of any block (an item matches any NBT). The cable
  // form keeps its own recipe, so it still converts to the block form.
  // check_pack: recipes
  const providerRecipe = 'ae2:network/blocks/pattern_providers_interface'
  // check_pack: end
  event.remove({ id: providerRecipe })
  event.shaped('ae2:pattern_provider', ['aba', 'cfd', 'aga'], {
    a: '#forge:ingots/iron',
    b: 'minecraft:crafting_table',
    c: 'ae2:annihilation_core',
    d: 'ae2:formation_core',
    f: 'ae2:facade',
    g: 'odd:pyrolyse_oven_liner'
  }).id(providerRecipe)

  // An addon's part takes a circuit of its tier where the mod asks for a cheap AE2 part.
  const logic = 'ae2:logic_processor'
  const engineering = 'ae2:engineering_processor'
  const calculation = 'ae2:calculation_processor'
  const capacity = 'ae2:capacity_card'
  const glowstone = 'minecraft:glowstone_dust'
  // check_pack: recipes
  const gates = [
    ['hv', engineering, 'expatternprovider:epp', 'expatternprovider:epp_upgrade', 'expatternprovider:ex_io_port',
      'expatternprovider:ex_molecular_assembler', 'expatternprovider:wireless_connector'],
    ['hv', logic, 'expatternprovider:ei', 'expatternprovider:ei_upgrade', 'advanced_ae:stock_export_bus',
      'advanced_ae:import_export_bus'],
    ['hv', calculation, 'expatternprovider:ebus_in', 'expatternprovider:ebus_out', 'expatternprovider:ebus_upgrade'],
    ['hv', capacity, 'expatternprovider:ex_drive', 'expatternprovider:ex_drive_upgrade'],
    ['ev', logic, 'expatternprovider:assembler_matrix_wall'],
    ['iv', logic, 'advanced_ae:smalladvpatpro', 'advanced_ae:eaeadvpatpro', 'advanced_ae:smallappupgrade'],
    ['iv', engineering, 'advanced_ae:largeappupgrade'],
    ['iv', glowstone, 'advanced_ae:reactionchamber']
  ]
  // check_pack: end
  gates.forEach(row => row.slice(2).forEach(id => event.replaceInput({ id: id }, row[1], `#gtceu:circuits/${row[0]}`)))

  // The reaction chamber asked for the vibration chamber that is gone.
  event.replaceInput({ output: 'advanced_ae:reaction_chamber' }, 'ae2:vibration_chamber', 'ae2:dense_energy_cell')

  // GregTech's certus works wherever AE2 names its own crystal. The tag also holds charged
  // certus, which config/almostunified/unify.json leaves alone.
  event.replaceInput({ mod: 'ae2' }, 'ae2:certus_quartz_crystal', '#forge:gems/certus_quartz')
})

ServerEvents.tags('item', event => {
  // check_pack: tags
  const hidden = 'c:hidden_from_recipe_viewers'
  const silicon = 'forge:silicon'
  // check_pack: end
  event.add(hidden, AE2_REPLACED.concat(AE2_DUPLICATES))
  event.add(silicon, 'gtceu:silicon_dust')
})
