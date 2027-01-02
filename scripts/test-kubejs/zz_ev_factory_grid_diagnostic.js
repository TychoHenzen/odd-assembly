// Test-only, read-only native AE grid diagnosis. Never mutates the network or observer.
global.oddEvFactoryGridDiagnostic = (() => {
  var Pos = Java.loadClass('net.minecraft.core.BlockPos')
  var GridPort = Java.loadClass('com.gregtechceu.gtceu.integration.ae2.machine.feature.IGridConnectedMachine')

  function marker(text) { console.info('ODD_EV_FACTORY_GRID ' + text) }

  function indexOf(grids, grid) {
    for (var index = 0; index < grids.length; ++index) {
      if (grids[index].equals(grid)) return index
    }
    grids.push(grid)
    return grids.length - 1
  }

  function countNodes(grid) {
    var count = 0, iterator = grid.getNodes().iterator()
    while (iterator.hasNext()) {
      iterator.next()
      count++
    }
    return count
  }

  function nativeNode(label, managed, grids) {
    var node = managed.getNode()
    marker(label + ' managed online=' + managed.isOnline() + ' powered=' + managed.isPowered() +
      ' active=' + managed.isActive() + ' booted=' + managed.hasGridBooted())
    if (!node) {
      marker(label + ' native node missing')
      return
    }
    var grid = node.getGrid()
    marker(label + ' node active=' + node.isActive() + ' online=' + node.isOnline() +
      ' powered=' + node.isPowered() + ' channels=' + node.getUsedChannels() + '/' + node.getMaxChannels() +
      ' meets=' + node.meetsChannelRequirements() + ' sides=' + String(node.getConnectedSides()))
    if (grid) {
      marker(label + ' grid=' + indexOf(grids, grid) + ' energy=' + grid.getEnergyService().isNetworkPowered() +
        ' stored=' + grid.getEnergyService().getStoredPower() + ' nodes=' + countNodes(grid))
    }
  }

  function parts(machine, grids) {
    var iterator = machine.getParts().iterator()
    while (iterator.hasNext()) {
      var part = iterator.next().self()
      var label = String(part.getDefinition().getId())
      marker(label + " gridPort=" + (part instanceof GridPort))
      if (!(part instanceof GridPort)) continue
      marker(label + ' partOnline=' + part.isOnline() + ' controllers=' + part.getControllers().size() +
        ' facing=' + String(part.getFrontFacing()))
      nativeNode(label, part.getMainNode(), grids)
    }
  }

  function drives(server, grids) {
    var sites = [[7, 242, 7], [8, 242, 7], [9, 242, 7], [7, 242, 8], [9, 242, 8]]
    for (var index = 0; index < sites.length; ++index) {
      var at = sites[index]
      var entity = server.overworld().getBlockEntity(new Pos(at[0], at[1], at[2]))
      if (!entity) {
        marker('drive ' + at.join(' ') + ' missing')
        continue
      }
      nativeNode('block ' + at.join(' '), entity.getMainNode(), grids)
    }
  }

  function report(ctx) {
    if ([20, 100, 300].indexOf(ctx.state.age) < 0) return
    var grids = []
    marker('age=' + ctx.state.age)
    try { parts(ctx.machine, grids) } catch (error) { marker('part diagnostic error ' + error) }
    try { drives(ctx.server, grids) } catch (error) { marker('drive diagnostic error ' + error) }
    marker('distinct grids=' + grids.length)
  }

  return {report: report}
})()
