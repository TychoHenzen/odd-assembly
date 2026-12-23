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
})
