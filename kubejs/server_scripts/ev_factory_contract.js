// The EV witness uses a reachable deterministic native EBF batch, not a later-tier material.
global.oddEvFactoryBatch = {
  // check_pack: recipes
  recipe: 'gtceu:electric_blast_furnace/tetrahedrite_metallurgy',
  // check_pack: end
  inputs: {
    dust: {keyId: 'gtceu:tetrahedrite_dust', amount: 1, stock: 'stockDust'},
    oxygen: {keyId: 'gtceu:oxygen', amount: 3000, stock: 'stockOxygen', fluid: true}
  },
  outputs: {
    oxide: {keyId: 'gtceu:cupric_oxide_dust', amount: 1, buffer: 'bufferOxide'},
    antimony: {keyId: 'gtceu:tiny_antimony_trioxide_dust', amount: 3, buffer: 'bufferAntimony'},
    sulfur: {keyId: 'gtceu:sulfur_dioxide', amount: 2000, buffer: 'bufferSulfur', fluid: true}
  },
  inputMarker: 'dust=1 oxygen=3000',
  outputMarker: 'oxide=1 antimony=3 sulfur=2000',
  keyMarker: 'dust oxygen oxide antimony sulfur',
  witnessPrefix: 'odd_ev_factory_banked_tetrahedrite_v1_'
}
