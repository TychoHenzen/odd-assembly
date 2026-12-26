// MV electronics (docs/ROADMAP.md, section 7.8). Chips and diodes pass through Lychee, Create
// and Botania on their way. lychee.js has the crystal bed, the coating and the developing.
ServerEvents.recipes(event => {
  event.remove({ id: 'gtceu:electrolyzer/decomposition_electrolyzing_silicon_dioxide' })
  event.recipes.gtceu.electrolyzer('odd:electrolyzed_silicon')
    .itemInputs('3x #forge:dusts/silicon_dioxide')
    .itemOutputs('gtceu:silicon_dust', 'odd:electrolyzed_silicon')
    .duration(60)
    .EUt(30)

  // The boule grows on eight seed crystals in place of gallium arsenide.
  event.remove({ id: 'gtceu:electric_blast_furnace/silicon_boule' })
  event.recipes.gtceu.electric_blast_furnace('odd:silicon_boule')
    .itemInputs('32x #forge:dusts/silicon', '8x odd:silicon_seed', 'odd:electrolyzed_silicon')
    .circuit(2)
    .itemOutputs('gtceu:silicon_boule')
    .duration(9000)
    .EUt(120)
    .blastFurnaceTemp(1784)

  // Photoresist is latex with silver salts. One bucket coats eight wafers.
  event.recipes.gtceu.mixer('odd:photoresist')
    .itemInputs('#forge:dusts/silver')
    .inputFluids('odd:latex 1000')
    .outputFluids('odd:photoresist 1000')
    .duration(200)
    .EUt(30)
  event.custom({
    type: 'create:mixing',
    ingredients: [{ tag: 'forge:dusts/silver' }, { fluid: 'odd:latex', nbt: {}, amount: 1000 }],
    results: [{ fluid: 'odd:photoresist', amount: 1000 }]
  }).id('odd:create/photoresist')
  event.custom({
    type: 'create:filling',
    ingredients: [{ item: 'gtceu:silicon_wafer' }, { fluid: 'odd:photoresist', nbt: {}, amount: 125 }],
    results: [{ item: 'odd:resist_wafer' }]
  }).id('odd:create/coat_wafer')
  // Phosphorus and naquadah wafers come after MV and keep their recipes.
  const lenses = {
    ram: 'green', ssoc: 'cyan', lpic: 'orange', cpu: 'light_blue', ulpic: 'blue', ilc: 'red'
  }
  const wafers = {
    ram: 'gtceu:ram_wafer', ssoc: 'gtceu:simple_soc_wafer', lpic: 'gtceu:lpic_wafer', cpu: 'gtceu:cpu_wafer',
    ulpic: 'gtceu:ulpic_wafer', ilc: 'gtceu:ilc_wafer'
  }
  Object.keys(lenses).forEach(chip => {
    event.remove({ id: `gtceu:laser_engraver/engrave_${chip}_silicon` })
    event.recipes.gtceu.laser_engraver(`odd:engrave_${chip}`)
      .itemInputs('odd:developed_wafer')
      .notConsumable(`#forge:lenses/${lenses[chip]}`)
      .itemOutputs(wafers[chip])
      .duration(900)
      .EUt(120)
  })

  // A mana pool dopes one small pile of gallium arsenide into four junctions,
  // so mana makes the rare gallium go four times as far. A junction takes the
  // place of the gallium arsenide in the diode recipes below.
  event.custom({
    type: 'botania:mana_infusion',
    input: { tag: 'forge:small_dusts/gallium_arsenide' },
    output: { item: 'odd:doped_junction', count: 4 },
    mana: 4000
  }).id('odd:botania/doped_junction')
  // The diodes from a silicon wafer (gtceu:assembler/diode_polyethylene_wafer
  // and diode_polyethylene_annealed_wafer) keep GregTech's own recipes, which
  // need no junction and no mana. Gallium arsenide itself goes into no
  // assembler recipe.
  ;['diode_glass', 'diode_glass_annealed', 'diode_polyethylene',
    'diode_polyethylene_annealed']
    .forEach(name => event.remove({ id: `gtceu:assembler/${name}` }))
  const diode = (name, wire, fluid, count) => event.recipes.gtceu.assembler(`odd:${name}`)
    .itemInputs(`4x #forge:fine_wires/${wire}`, 'odd:doped_junction')
    .inputFluids(`gtceu:${fluid} 144`)
    .itemOutputs(`${count}x gtceu:diode`)
    .duration(400)
    .EUt(30)
  diode('diode_glass', 'copper', 'glass', 1)
  diode('diode_glass_annealed', 'annealed_copper', 'glass', 2)
  diode('diode_polyethylene', 'copper', 'polyethylene', 2)
  diode('diode_polyethylene_annealed', 'annealed_copper', 'polyethylene', 4)
})
