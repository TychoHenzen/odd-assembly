// Test-only: real minimum EBF shell, no forced formation or recipe progress.
global.oddEvFactorySite = (() => {
  const Pos = Java.loadClass('net.minecraft.core.BlockPos')
  const Machine = Java.loadClass('com.gregtechceu.gtceu.api.machine.MetaMachine')
  // Separate story between Basic (<=236) and World (>=244).
  const center = [8, 238, 7]
  const ids = {
    X: 'gtceu:heatproof_machine_casing',
    C: 'gtceu:kanthal_coil_block',
    M: 'gtceu:lv_muffler_hatch[facing=up]',
    S: 'gtceu:electric_blast_furnace[facing=north]',
    I: 'gtceu:me_input_bus[facing=up]',
    O: 'gtceu:me_output_bus[facing=up]',
    F: 'gtceu:me_input_hatch[facing=up]',
    D: 'gtceu:me_output_hatch[facing=up]',
    E: 'gtceu:hv_energy_input_hatch[facing=east]',
    A: 'gtceu:auto_maintenance_hatch[facing=west]',
  }
  // Literal pinned GT v7.5.3 pattern, reversed aisles for north-facing controller.
  const aisles = [
    ['ASE', 'CCC', 'CCC', 'IOF'],
    ['XXX', 'C#C', 'C#C', 'DMX'],
    ['XXX', 'CCC', 'CCC', 'XXX'],
  ]

  function require(condition, message) {
    if (!condition) throw message
  }

  function requireEmpty(level, x, y, z) {
    require(x >= 0 && x < 16 && z >= 0 && z < 16 && y >= 237 && y <= 243,
      'EV factory fixture outside starter story')
    require(String(level.getBlock(x, y, z).id) === 'minecraft:air',
      'Occupied EV factory site ' + [x, y, z].join(' '))
  }

  function preflight(level) {
    for (var x = 6; x <= 10; x++) {
      for (var y = 237; y <= 243; y++) {
        for (var z = 6; z <= 10; z++) requireEmpty(level, x, y, z)
      }
    }
  }

  function place(server, x, y, z, state) {
    var expected = state.split('[')[0]
    require(server.runCommandSilent('setblock ' + [x, y, z, state].join(' ')) > 0,
      'Failed native fixture placement ' + state)
    require(String(server.overworld().getBlock(x, y, z).id) === expected,
      'Wrong native fixture block ' + state)
  }

  function shell(server) {
    preflight(server.overworld())
    // Install controller last so native pattern evaluation can see its shell.
    for (var zIndex = 0; zIndex < aisles.length; zIndex++) {
      for (var yIndex = 0; yIndex < 4; yIndex++) {
        for (var xIndex = 0; xIndex < 3; xIndex++) {
          var symbol = aisles[zIndex][yIndex][xIndex]
          if (symbol === '#' || symbol === 'S') continue
          place(server, 7 + xIndex, 238 + yIndex, 7 + zIndex, ids[symbol])
        }
      }
    }
    place(server, center[0], center[1], center[2], ids.S)
    // Directly adjacent AE2 full blocks connect exposed UP sides, no cable NBT.
    place(server, 7, 242, 7, 'ae2:drive')
    place(server, 8, 242, 7, 'ae2:drive')
    place(server, 9, 242, 7, 'ae2:drive')
    place(server, 9, 242, 8, 'ae2:creative_energy_cell')
  }

  function completeGrid(server) {
    place(server, 7, 242, 8, 'ae2:drive')
  }

  function machine(server) {
    return Machine.getMachine(server.overworld(), new Pos(center[0], center[1], center[2]))
  }

  function energyHatch(server) {
    return Machine.getMachine(server.overworld(), new Pos(9, 238, 7))
  }

  function drive(server) {
    return server.overworld().getBlockEntity(new Pos(7, 242, 7))
  }

  return {require: require, shell: shell, completeGrid: completeGrid,
    machine: machine, energyHatch: energyHatch, drive: drive}
})()
