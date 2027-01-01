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

  function insideChunk(n) { return n >= 0 && n < 16 }
  function insideStory(at) {
    return insideChunk(at[0]) && insideChunk(at[2]) && at[1] >= 237 && at[1] <= 243
  }

  function requireEmpty(level, at) {
    require(insideStory(at), 'EV factory fixture outside starter story')
    require(String(level.getBlock(at[0], at[1], at[2]).id) === 'minecraft:air',
      'Occupied EV factory site ' + at.join(' '))
  }

  function preflight(level) {
    for (var x = 6; x <= 10; x++) {
      for (var y = 237; y <= 243; y++) {
        for (var z = 6; z <= 10; z++) requireEmpty(level, [x, y, z])
      }
    }
  }

  function blockId(state) { return state.split('[')[0] }

  function place(server, at, state) {
    require(server.runCommandSilent('setblock ' + at.join(' ') + ' ' + state) > 0,
      'Failed native fixture placement ' + state)
    require(String(server.overworld().getBlock(at[0], at[1], at[2]).id) === blockId(state),
      'Wrong native fixture block ' + state)
  }

  function placeRow(server, zIndex, yIndex) {
    for (var xIndex = 0; xIndex < 3; xIndex++) {
      var symbol = aisles[zIndex][yIndex][xIndex]
      if (symbol === '#' || symbol === 'S') continue
      place(server, [7 + xIndex, 238 + yIndex, 7 + zIndex], ids[symbol])
    }
  }

  function shell(server, playerPlacesController) {
    preflight(server.overworld())
    // Install controller last so native pattern evaluation can see its shell.
    for (var zIndex = 0; zIndex < aisles.length; zIndex++) {
      for (var yIndex = 0; yIndex < 4; yIndex++) placeRow(server, zIndex, yIndex)
    }
    if (!playerPlacesController) place(server, center, ids.S)
    // Directly adjacent AE2 full blocks connect exposed UP sides, no cable NBT.
    place(server, [7, 242, 7], 'ae2:drive')
    place(server, [8, 242, 7], 'ae2:drive')
    place(server, [9, 242, 7], 'ae2:drive')
    place(server, [9, 242, 8], 'ae2:creative_energy_cell')
  }

  function ownedShell(server) {
    requireEmpty(server.overworld(), [8, 237, 5])
    shell(server, true)
    place(server, [8, 237, 7], "minecraft:stone")
    place(server, [8, 237, 5], "minecraft:stone")
  }

  function completeGrid(server) {
    // Drive fronts exclude networking; expose north toward the existing drive's south.
    place(server, [7, 242, 8], 'ae2:drive[facing=south]')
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
    machine: machine, energyHatch: energyHatch, drive: drive, ownedShell: ownedShell}
})()
