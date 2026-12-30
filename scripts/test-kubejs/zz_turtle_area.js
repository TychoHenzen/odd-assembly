// Test-server only: exercise real automation inside a legal-sized test area far
// from the player's platform. Do not draw walls here: the basic fixture tests
// the guard itself with an air target across its temporarily staged edge.
(() => {
const areas = {
  basic: [250, 250, 1], fields: [255, 250, 4], world: [253, 250, 2],
}
const keys = ['odd_spawn_boundary_center_x', 'odd_spawn_boundary_center_z',
  'odd_spawn_boundary_level']
let before = null

function valueAt(data, key) {
  return data.contains(key) ? Number(data.getInt(key)) : null
}
function writeValue(data, key, value) {
  if (value !== null) {
    data.putInt(key, value)
    return
  }
  // CompoundTag.remove(String), pinned Forge's SRG name.
  const type = Java.loadClass('java.lang.String')
  const remove = data.getClass().getMethod('m_128473_', [type])
  remove.invoke(data, [key])
}
function apply(data, values) {
  keys.forEach((key, index) => writeValue(data, key, values[index]))
  if (keys.some((key, index) => valueAt(data, key) !== values[index])) {
    throw new Error('test area state mismatch')
  }
}
function prepare(server, group) {
  if (server.players.size() || before) {
    throw new Error('test area requires an idle disposable server')
  }
  const data = server.persistentData
  before = keys.map(key => valueAt(data, key))
  const area = areas[group]
  apply(data, area)
  console.info('ODD_TURTLE_AREA READY ' + group + ' ' + area.join(' '))
  return 1
}
function restore(server) {
  if (server.players.size() || !before) {
    throw new Error('no idle test area to restore')
  }
  apply(server.persistentData, before)
  before = null
  console.info('ODD_TURTLE_AREA RESTORED')
  return 1
}
function register(event, name, action) {
  event.register(event.commands.literal('odd_test_turtle_area_' + name)
    .requires(source => source.hasPermission(4))
    .executes(context => action(context.source.server)))
}
ServerEvents.commandRegistry(event => {
  Object.keys(areas).forEach(group => {
    register(event, group, server => prepare(server, group))
  })
  register(event, 'restore', restore)
})
})();
