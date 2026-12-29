// check_pack: ignore (dimension)
const SPAWN_DIMENSION = 'minecraft:overworld'
// check_pack: end
const LEVEL_KEY = 'odd_spawn_boundary_level'
const SPAWN_CENTER_X = 'odd_spawn_boundary_center_x',
  SPAWN_CENTER_Z = 'odd_spawn_boundary_center_z'
const SPAWN_BOUNDARY_TIERS = {
  steam: [1, [['odd:bronze_coin', 9]]],
  lv: [2, [['odd:steel_coin', 4], ['odd:bronze_coin', 6]]],
  mv: [3, [['odd:aluminium_coin', 2], ['odd:steel_coin', 4]]],
  hv: [4, [['odd:aluminium_coin', 2], ['odd:steel_coin', 9]]]
}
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
function drawSpawnBoundary(server, level, block) {
  const {x, z} = boundaryCenter(server)
  const left = (x - level) * 16 - 1, right = (x + level + 1) * 16
  const near = (z - level) * 16 - 1, far = (z + level + 1) * 16
  const edges = [[left, near, left, far], [right, near, right, far],
    [left + 1, near, right - 1, near], [left + 1, far, right - 1, far]]
  const world = server.overworld()
  const bottom = world.getMinBuildHeight(), top = world.getMaxBuildHeight() - 1
  const replace = block === WALL ? 'air' : WALL
  function fillSlice([x1, z1, x2, z2], y) {
    const bounds = [x1, y, z1, x2, Math.min(y + 199, top), z2].join(' ')
    const cmd = 'fill ' + bounds + ' ' + block + ' replace ' + replace
    server.runCommandSilent('execute in ' + SPAWN_DIMENSION + ' run ' + cmd)
  }
  edges.forEach(edge => {
    for (let y = bottom; y <= top; y += 200) fillSlice(edge, y)
  })
}
function advanceSpawnBoundary(server, tier) {
  const target = SPAWN_BOUNDARY_TIERS[tier][0], current = boundaryLevel(server)
  if (target <= current) return false
  drawSpawnBoundary(server, current, 'air');
  server.persistentData.putInt(LEVEL_KEY, target)
  drawSpawnBoundary(server, target, WALL);
  return true;
}
function giveTierCoins(source, tier) {
  const player = source.entity, server = source.server
  if (!player || !player.isPlayer()) return false
  const give = ([item, count]) =>
    server.runCommandSilent(`give ${player.name.string} ${item} ${count}`)
  SPAWN_BOUNDARY_TIERS[tier][1].forEach(give)
  return true
}
function spawnStatus(tier, size, claim, changed) {
  const prefix = claim ? 'Tier reward claimed. ' : ''
  if (changed) return `${prefix}Spawn footprint expanded to ${size}`;
  if (claim) return `${prefix}Spawn footprint remains ${size}`;
  return `Spawn footprint already includes the ${tier} tier.`;
}
function boundaryMessage(source, tier, claim) {
  if (claim && !giveTierCoins(source, tier)) return 0
  const changed = advanceSpawnBoundary(source.server, tier)
  const width = 2 * boundaryLevel(source.server) + 1
  const size = `${width} by ${width} chunks.`
  source.sendSuccess(Text.of(spawnStatus(tier, size, claim, changed)), false)
  return 1
}
ServerEvents.commandRegistry(event => {
  ['odd_spawn_expand', 'odd_spawn_claim'].forEach(name => {
    let line = event.commands.literal(name)
    Object.keys(SPAWN_BOUNDARY_TIERS).forEach(tier => {
      line = line.then(event.commands.literal(tier).executes(context =>
        boundaryMessage(context.source, tier, name === 'odd_spawn_claim')))
    })
    event.register(line.requires(source => source.hasPermission(2)))
  });
});
PlayerEvents.loggedIn(event => drawSpawnBoundary(event.player.server,
  boundaryLevel(event.player.server), WALL));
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
