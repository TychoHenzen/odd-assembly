// Compact Crafting (docs/ROADMAP.md, section 7.1). Four field projectors around a 3x3x3
// space shrink what stands in it. KubeJS cannot read this recipe type from a script, so the
// recipe is a data file: kubejs/data/odd/recipes/compact_crafting/miniaturized_frame.json.
//
// One field gives four frames, so an MV factory of 60 machines needs 15 fields and 390
// frame boxes. That is too much to place by hand and little for a turtle. The ender pearl
// ties the field to the mob farm, which Blood Magic also needs at MV. The turtle program
// "frames" in kubejs/data/computercraft/lua/rom runs the recipe.
ServerEvents.recipes(event => {
  // The mod's examples make diamonds from glass and obsidian, from redstone and iron, and
  // from glass and iron. They would replace the sieve and the diamonds from a blast.
  event.remove({ id: 'compactcrafting:compact_walls' })
  event.remove({ id: 'compactcrafting:medium_glass_walls_obsidian_center' })
  event.remove({ id: 'compactcrafting:basic_mixed_medium_iron' })

  // Every way to make an MV hull takes one frame.
  event.remove({ output: 'gtceu:mv_machine_hull', mod: 'gtceu' })
  event.shaped('gtceu:mv_machine_hull', ['PLP', 'CHC', ' F '], {
    P: '#forge:plates/wrought_iron',
    L: '#forge:plates/aluminium',
    C: 'gtceu:copper_single_cable',
    H: 'gtceu:mv_machine_casing',
    F: 'odd:miniaturized_frame'
  }).id('odd:compact_crafting/mv_machine_hull')
  ;['copper', 'annealed_copper'].forEach(metal => {
    event.recipes.gtceu.assembler(`odd:mv_machine_hull_${metal}`)
      .itemInputs('gtceu:mv_machine_casing', `2x gtceu:${metal}_single_cable`, 'odd:miniaturized_frame')
      .inputFluids('gtceu:polyethylene 288')
      .itemOutputs('gtceu:mv_machine_hull')
      .duration(50)
      .EUt(16)
  })
})
