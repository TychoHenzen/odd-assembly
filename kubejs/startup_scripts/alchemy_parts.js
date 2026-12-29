// The parts that Blood Magic's alchemy table, alchemy array and reaction
// chamber make (docs/ROADMAP.md, section 7.6). An MV motor, piston or pump
// takes one. The recipes are in server_scripts/alchemy.js, and the textures
// come from scripts/art/make_textures.py.
StartupEvents.registry('item', event => {
  const part = (name, displayName) => event.create(`odd:${name}`)
    .displayName(displayName)
    // check_pack: ignore
    .texture(`odd:item/${name}`)
    // check_pack: end
  part('oiled_bearing', 'Oiled Bearing')
  part('etched_rod', 'Array-Etched Rod')
  part('cut_gasket', 'Cut Gasket')
})
