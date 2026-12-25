// Compact Crafting (docs/ROADMAP.md, sections 7.1 and 7.8). Four field projectors around a
// 3x3x3 space shrink what stands in it. KubeJS cannot read this recipe type from a script, so
// scripts/gen_fields.py writes the recipes as data files, together with the layouts for the
// turtle program "field".
//
// An MV factory of 60 machines needs 15 fields of frames, 15 fields of machine cores and a
// field of coils for each group of 6 coils, which is far too much to place by hand.

// Which core each MV machine takes. Hatches, buses, buffers, transformers and diodes keep the
// plain hull, because a player needs them by the dozen. So do AE2's controller and drive.
const MV_CORES = {
  // Things that hit, cut and pull.
  forge: ['mv_bender', 'mv_lathe', 'mv_cutter', 'mv_wiremill', 'mv_forming_press', 'mv_forge_hammer', 'mv_macerator',
    'mv_compressor', 'mv_rock_crusher', 'mv_block_breaker', 'mv_miner', 'mv_sifter', 'mv_packer'],
  // Things that burn and melt.
  thermal: ['mv_electric_furnace', 'mv_alloy_smelter', 'mv_arc_furnace', 'mv_extruder', 'mv_fluid_heater',
    'mv_fluid_solidifier', 'mv_thermal_centrifuge', 'pyrolyse_oven', 'gas_turbine_mv', 'steam_turbine_mv',
    'diesel_generator_mv'],
  // Things that stir, pump and split.
  reaction: ['mv_chemical_reactor', 'mv_electrolyzer', 'mv_centrifuge', 'mv_mixer', 'mv_autoclave', 'mv_brewery',
    'mv_distillery', 'mv_fermenter', 'mv_extractor', 'mv_ore_washer', 'mv_chemical_bath', 'mv_canner',
    'mv_gas_collector', 'mv_air_scrubber', 'mv_pump'],
  // Things that decide, aim and measure.
  logic: ['mv_assembler', 'mv_circuit_assembler', 'mv_laser_engraver', 'mv_scanner', 'mv_polarizer',
    'mv_electromagnetic_separator', 'mv_item_collector', 'mv_fisher', 'mv_world_accelerator', 'mv_buffer',
    'central_monitor']
}

ServerEvents.recipes(event => {
  // The mod's examples make diamonds from glass and obsidian, from redstone and iron, and
  // from glass and iron. They would replace the sieve and the diamonds from a blast.
  event.remove({ id: 'compactcrafting:compact_walls' })
  event.remove({ id: 'compactcrafting:medium_glass_walls_obsidian_center' })
  event.remove({ id: 'compactcrafting:basic_mixed_medium_iron' })
  // A chicken of wool, which gives a spawn egg.
  event.remove({ id: 'compactcrafting:chicken' })

  // A wall takes a facade cover of any block (an item matches any NBT), so
  // 26 walls take 4 covers and the cover is a part of every room.
  // check_pack: recipes
  const wallRecipe = 'compactmachines:wall'
  // check_pack: end
  event.remove({ id: wallRecipe })
  event.shaped('8x compactmachines:wall', ['DDD', 'DFD', 'DDD'], {
    D: 'minecraft:polished_deepslate',
    F: 'gtceu:facade_cover'
  }).id(wallRecipe)

  // Every way to make an MV hull takes one frame, two stone insulators from a chisel
  // (chisel.js) and a block of metamorphic stone from a marimorphosis (botania.js). The
  // first hulls come from the grid, where the stone takes the place of one iron plate,
  // because the assembler recipe asks for polyethylene and the MV chemical reactor that
  // makes it needs hulls.
  event.remove({ output: 'gtceu:mv_machine_hull', mod: 'gtceu' })
  event.shaped('gtceu:mv_machine_hull', ['PLM', 'CHC', 'IFI'], {
    P: '#forge:plates/wrought_iron',
    L: '#forge:plates/aluminium',
    M: '#odd:metamorphic_stones',
    C: 'gtceu:copper_single_cable',
    H: 'gtceu:mv_machine_casing',
    F: 'odd:miniaturized_frame',
    I: 'odd:stone_insulator'
  }).id('odd:compact_crafting/mv_machine_hull')
  ;['copper', 'annealed_copper'].forEach(metal => {
    event.recipes.gtceu.assembler(`odd:mv_machine_hull_${metal}`)
      .itemInputs('gtceu:mv_machine_casing', `2x gtceu:${metal}_single_cable`, 'odd:miniaturized_frame',
        '2x odd:stone_insulator', '#odd:metamorphic_stones')
      .inputFluids('gtceu:polyethylene 288')
      .itemOutputs('gtceu:mv_machine_hull')
      .duration(50)
      .EUt(16)
  })

  // Windings. Twelve of them hold what GregTech's assembler takes for six coils, so taking a
  // coil apart gives back what went in.
  const winding = (metal, foil) => {
    event.remove({ id: `gtceu:assembler/coil_${metal}` })
    event.shaped(`odd:${metal}_winding`, ['FWF', 'WRW', 'FWF'], {
      F: `#forge:foils/${foil}`,
      W: `gtceu:${metal}_double_wire`,
      R: '#forge:rods/iron'
    }).id(`odd:compact_crafting/${metal}_winding`)
    event.recipes.gtceu.assembler(`odd:${metal}_winding`)
      .itemInputs(`4x gtceu:${metal}_double_wire`, `4x #forge:foils/${foil}`, '#forge:rods/iron')
      .itemOutputs(`odd:${metal}_winding`)
      .duration(80)
      .EUt(16)
  }
  winding('cupronickel', 'bronze')
  winding('kanthal', 'aluminium')

  Object.keys(MV_CORES).forEach(kind => MV_CORES[kind].forEach(machine => {
    // check_pack: ignore
    event.replaceInput({ id: `gtceu:shaped/${machine}` }, 'gtceu:mv_machine_hull', `odd:${kind}_core`)
    // check_pack: end
  }))
  event.replaceInput({ id: 'gtceu:assembler/mv_fluid_drilling_rig' }, 'gtceu:mv_machine_hull', 'odd:reaction_core')

  // Compact Machines (section 9). The rooms come from a field, so the crafting table loses them.
  ;['tiny', 'small', 'normal', 'large', 'giant', 'maximum'].forEach(size => {
    event.remove({ id: `compactmachines:machine_${size}` })
  })
})
