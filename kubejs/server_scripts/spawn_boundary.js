// check_pack: ignore (dimension)
const SPAWN_DIMENSION = 'minecraft:overworld'
// check_pack: end
const LEVEL_KEY = 'odd_spawn_boundary_level'
const SPAWN_CENTER_X = 'odd_spawn_boundary_center_x',
  SPAWN_CENTER_Z = 'odd_spawn_boundary_center_z'
const SkyblockData = Java.loadClass(
  'de.melanx.skyblockbuilder.data.SkyblockSavedData')
function boundaryCenter(server) {
  const data = server.persistentData
  if (!data.contains(SPAWN_CENTER_X)) {
    const team = SkyblockData.get(server.overworld()).getSpawn()
    const spawn = team.getIsland().getCenter()
    data.putInt(SPAWN_CENTER_X, Math.floor(spawn.x / 16))
    data.putInt(SPAWN_CENTER_Z, Math.floor(spawn.z / 16))
  }
  return { x: data.getInt(SPAWN_CENTER_X), z: data.getInt(SPAWN_CENTER_Z) };
}
const boundaryLevel = server => server.persistentData.getInt(LEVEL_KEY);
const WALL = 'compactmachines:wall'
function prepareSpawnBoundary(server, radius) {
  return global.oddSpawnWalls.prepare(server, boundaryCenter(server), radius)
}
function advanceSpawnBoundary(server, target) {
  const current = boundaryLevel(server)
  if (target <= current) return false
  const previous = prepareSpawnBoundary(server, current)
  const next = prepareSpawnBoundary(server, target)
  next(WALL)
  previous('air')
  server.persistentData.putInt(LEVEL_KEY, target)
  return true;
}
global.oddSpawnBoundary = {
  level: boundaryLevel,
  advance: advanceSpawnBoundary,
}
PlayerEvents.loggedIn(event => {
  const server = event.player.server
  prepareSpawnBoundary(server, boundaryLevel(server))(WALL)
});
function outsideBoundary(event) {
  const server = event.player.server, pos = event.block.pos
  const {x, z} = boundaryCenter(server), radius = boundaryLevel(server)
  return Math.abs(Math.floor(pos.x / 16) - x) > radius
    || Math.abs(Math.floor(pos.z / 16) - z) > radius;
}
function guardBuild(event, denied) {
  const overworld = String(event.level.dimension) === SPAWN_DIMENSION
  if (overworld && event.player && denied(event)) event.cancel()
}
BlockEvents.placed(event => guardBuild(event,
  e => !e.player.isCreative() && outsideBoundary(e)));
BlockEvents.broken(event => guardBuild(event,
  e => outsideBoundary(e) || e.block.id === WALL));
