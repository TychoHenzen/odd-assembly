// Four exact formed parts on one active grid; no nearby unrelated ports.
global.oddEvFactoryPorts = (() => {
  var GridPort = Java.loadClass('com.gregtechceu.gtceu.integration.ae2.machine.feature.IGridConnectedMachine')
  var ids = ['gtceu:me_input_bus', 'gtceu:me_output_bus', 'gtceu:me_input_hatch', 'gtceu:me_output_hatch']

  function accepted(part, ports, id) {
    return part instanceof GridPort && !ports[id] && part.isOnline() && part.getControllers().size() === 1
  }

  function connectedGrid(part) {
    var node = part.getMainNode().getNode()
    return node && node.isActive() ? node.getGrid() : null
  }

  function addPort(part, connection, id) {
    if (!accepted(part, connection.ports, id)) return false
    var current = connectedGrid(part)
    if (!current || (connection.grid && !connection.grid.equals(current))) return false
    connection.grid = current
    connection.ports[id] = part
    return true
  }

  function collectPorts(controller) {
    var parts = controller.getParts().iterator()
    var connection = {grid: null, ports: {}}
    while (parts.hasNext()) {
      var part = parts.next().self()
      var id = String(part.getDefinition().getId())
      if (ids.indexOf(id) < 0) continue
      if (!addPort(part, connection, id)) return null
    }
    return connection
  }

  function network(controller) {
    if (!controller.isFormed()) return null
    var connection = collectPorts(controller)
    return connection && Object.keys(connection.ports).length === 4 ? connection : null
  }

  function samePorts(a, b) {
    return a.grid.equals(b.grid) && ids.every(id => a.ports[id].equals(b.ports[id]))
  }
  return {network: network, samePorts: samePorts}
})()
