// Blood Magic's alchemy table, array and reaction chamber each make a part that
// an MV motor, piston or pump takes (docs/ROADMAP.md, section 7.6). The motor
// and the piston are made in stations.js, and the pump in blood_magic.js.
ServerEvents.recipes(event => {
  // The table mixes two steel rings and plant oil into four bearings. A
  // weak blood orb is enough. Every motor takes one.
  event.custom({
    type: 'bloodmagic:alchemytable',
    input: [
      { tag: 'forge:rings/steel' },
      { tag: 'forge:rings/steel' },
      { item: 'bloodmagic:plantoil' }
    ],
    output: { item: 'odd:oiled_bearing', count: 4 },
    syphon: 500,
    ticks: 100,
    upgradeLevel: 1
  }).id('odd:blood_magic/oiled_bearing')

  // A rod that lies in an alchemy array with a slate vial takes a rune. The
  // piston takes it in place of an aluminium rod.
  event.custom({
    type: 'bloodmagic:array',
    baseinput: { tag: 'forge:rods/aluminium' },
    addedinput: { item: 'bloodmagic:slate_vial' },
    output: { item: 'odd:etched_rod' },
    // check_pack: ignore
    texture: 'bloodmagic:textures/models/alchemyarrays/bindingarray.png'
    // check_pack: end
  }).id('odd:blood_magic/etched_rod')

  // The chamber cuts a gasket out of a rubber plate with a cutting fluid.
  // The pump takes one.
  event.custom({
    type: 'bloodmagic:arc',
    consumeingredient: false,
    input: { tag: 'forge:plates/rubber' },
    inputsize: 1,
    mainoutputchance: 0.0,
    output: { item: 'odd:cut_gasket' },
    tool: { tag: 'bloodmagic:arc/cuttingfluid' }
  }).id('odd:blood_magic/cut_gasket')
})
