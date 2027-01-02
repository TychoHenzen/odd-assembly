// Real native matrix geometry: 5x3x3 with 28 frames, 14 faces, three cores.
global.oddEvHeadlessMatrixSite = (() => {
  function need(ok, message) { global.oddEvFactorySite.require(ok, message) }
  function edge(value, max) { return value === 0 || value === max ? 1 : 0 }
  function cell(x, y, z) {
    var boundaries = edge(x, 4) + edge(y, 2) + edge(z, 2)
    if (boundaries >= 2) return 'assembler_matrix_frame'
    if (boundaries === 1) return 'assembler_matrix_wall'
    return ['assembler_matrix_pattern', 'assembler_matrix_crafter', 'assembler_matrix_speed'][x - 1]
  }
  function tiles() {
    var result = []
    for (var xi = 0; xi < 5; xi++) {
      for (var yi = 0; yi < 3; yi++) {
        for (var zi = 0; zi < 3; zi++) {
          result[result.length] = [2 + xi, 230 + yi, 8 + zi, 'expatternprovider:' + cell(xi, yi, zi)]
        }
      }
    }
    return result
  }
  function inRange(value, min, max) { return value >= min && value <= max }
  function preflight(server, positions) {
    var level = server.overworld()
    for (var i = 0; i < positions.length; i++) {
      var at = positions[i]
      need(inRange(at[0], 0, 15) && inRange(at[2], 0, 15) && inRange(at[1], 230, 232),
        'AE2 matrix outside dedicated fixture volume')
      need(String(level.getBlock(at[0], at[1], at[2]).id) === 'minecraft:air', 'Occupied AE2 matrix fixture site')
    }
  }
  function place(server, positions) {
    preflight(server, positions)
    for (var i = 0; i < positions.length; i++) {
      var at = positions[i], id = at[3].split('[')[0]
      need(server.runCommandSilent('setblock ' + at.slice(0, 3).join(' ') + ' ' + at[3]) > 0,
        'Matrix block rejected: ' + at.join(' '))
      need(String(server.overworld().getBlock(at[0], at[1], at[2]).id) === id, 'Matrix block mismatch: ' + at.join(' '))
    }
  }
  function setup(server) {
    var network = [[2,230,11,'ae2:drive[facing=west]'], [3,230,11,'ae2:1k_crafting_storage'],
      [2,230,12,'ae2:creative_energy_cell']]
    place(server, tiles().concat(network))
  }
  function tile(server, x, y, z) {
    return server.overworld().getBlockEntity(new (Java.loadClass('net.minecraft.core.BlockPos'))(x, y, z))
  }
  return {tiles: tiles, setup: setup, pattern: server => tile(server, 3, 231, 9),
    crafter: server => tile(server, 4, 231, 9), drive: server => tile(server, 2, 230, 11)}
})()
