const SPAWN_BOUNDARY_KEY = 'odd_spawn_boundary_level'
// check_pack: ignore (dimension)
const SPAWN_DIMENSION = 'minecraft:overworld'
// check_pack: end
const SPAWN_BOUNDARY_CENTER_X = 'odd_spawn_boundary_center_x'
const SPAWN_BOUNDARY_CENTER_Z = 'odd_spawn_boundary_center_z'
const SPAWN_BOUNDARY_TIERS = {
  steam: 1,
  lv: 2,
  mv: 3,
  hv: 4
}
const SPAWN_BOUNDARY_CLAIM_COINS = {
  steam: [['odd:bronze_coin', 9]],
  lv: [['odd:steel_coin', 4], ['odd:bronze_coin', 6]],
  mv: [['odd:aluminium_coin', 2], ['odd:steel_coin', 4]],
  hv: [['odd:aluminium_coin', 2], ['odd:steel_coin', 9]]
}

function boundaryCenter(server) {
  const data = server.persistentData
  if (!data.contains(SPAWN_BOUNDARY_CENTER_X)) {
    const spawn = server.overworld().getSharedSpawnPos()
    data.putInt(SPAWN_BOUNDARY_CENTER_X, Math.floor(spawn.x / 16))
    data.putInt(SPAWN_BOUNDARY_CENTER_Z, Math.floor(spawn.z / 16))
  }
  return {
    x: data.getInt(SPAWN_BOUNDARY_CENTER_X),
    z: data.getInt(SPAWN_BOUNDARY_CENTER_Z)
  }
}

function drawSpawnBoundary(server, level, block, replace) {
  const center = boundaryCenter(server)
  const minX = (center.x - level) * 16
  const maxX = (center.x + level + 1) * 16 - 1
  const minZ = (center.z - level) * 16
  const maxZ = (center.z + level + 1) * 16 - 1
  const bottom = server.overworld().getMinBuildHeight()
  const top = server.overworld().getMaxBuildHeight() - 1
  const fill = (x1, z1, x2, z2) => {
    for (let y = bottom; y <= top; y += 200) {
      const endY = Math.min(y + 199, top)
      server.runCommandSilent(
        `execute in ${SPAWN_DIMENSION} run fill ${x1} ${y} ${z1} ${x2} ${endY} ${z2} ${block} replace ${replace}`
      )
    }
  }
  fill(minX - 1, minZ - 1, minX - 1, maxZ + 1)
  fill(maxX + 1, minZ - 1, maxX + 1, maxZ + 1)
  fill(minX, minZ - 1, maxX, minZ - 1)
  fill(minX, maxZ + 1, maxX, maxZ + 1)
}

function advanceSpawnBoundary(server, tier) {
  const target = SPAWN_BOUNDARY_TIERS[tier]
  if (!target) return false
  const data = server.persistentData
  const current = data.getInt(SPAWN_BOUNDARY_KEY)
  if (target <= current) return false
  drawSpawnBoundary(server, current, 'air', 'compactmachines:wall')
  data.putInt(SPAWN_BOUNDARY_KEY, target)
  drawSpawnBoundary(server, target, 'compactmachines:wall', 'air')
  return true
}

function isInsideSpawnBoundary(server, pos) {
  const center = boundaryCenter(server)
  const radius = server.persistentData.getInt(SPAWN_BOUNDARY_KEY)
  return Math.abs(Math.floor(pos.x / 16) - center.x) <= radius
    && Math.abs(Math.floor(pos.z / 16) - center.z) <= radius
}

function claimSpawnBoundary(server, player, tier) {
  const coins = SPAWN_BOUNDARY_CLAIM_COINS[tier]
  if (!coins) return false
  coins.forEach(([item, count]) => {
    server.runCommandSilent(`give ${player.name.string} ${item} ${count}`)
  })
  return advanceSpawnBoundary(server, tier)
}

PlayerEvents.loggedIn(event => {
  const server = event.player.server
  const level = server.persistentData.getInt(SPAWN_BOUNDARY_KEY)
  drawSpawnBoundary(server, level, 'compactmachines:wall', 'air')
})

ServerEvents.commandRegistry(event => {
  const commands = event.commands
  let command = commands.literal('odd_spawn_expand')
  Object.keys(SPAWN_BOUNDARY_TIERS).forEach(tier => {
    command = command.then(commands.literal(tier).executes(context => {
      const changed = advanceSpawnBoundary(context.source.server, tier)
      const width = 2 * context.source.server.persistentData.getInt(SPAWN_BOUNDARY_KEY) + 1
      context.source.sendSuccess(
        Text.of(changed
          ? `Spawn footprint expanded to ${width} by ${width} chunks.`
          : `Spawn footprint already includes the ${tier} tier.`),
        false
      )
      return 1
    }))
  })
  event.register(command.requires(source => source.hasPermission(2)))

  let claim = commands.literal('odd_spawn_claim')
  Object.keys(SPAWN_BOUNDARY_CLAIM_COINS).forEach(tier => {
    claim = claim.then(commands.literal(tier).executes(context => {
      const player = context.source.entity
      if (!player || !player.isPlayer()) return 0
      const changed = claimSpawnBoundary(context.source.server, player, tier)
      const width = 2 * context.source.server.persistentData.getInt(SPAWN_BOUNDARY_KEY) + 1
      context.source.sendSuccess(
        Text.of(changed
          ? `Tier reward claimed. Spawn footprint expanded to ${width} by ${width} chunks.`
          : `Tier reward claimed. Spawn footprint remains ${width} by ${width} chunks.`),
        false
      )
      return 1
    }))
  })
  event.register(claim.requires(source => source.hasPermission(2)))
})

BlockEvents.placed(event => {
  if (String(event.level.dimension) !== SPAWN_DIMENSION) return
  if (!event.player || event.player.isCreative()) return
  if (!isInsideSpawnBoundary(event.player.server, event.block.pos)) event.cancel()
})

BlockEvents.broken(event => {
  if (String(event.level.dimension) !== SPAWN_DIMENSION) return
  if (!event.player) return
  if (!isInsideSpawnBoundary(event.player.server, event.block.pos)
    || event.block.id === 'compactmachines:wall') event.cancel()
})
