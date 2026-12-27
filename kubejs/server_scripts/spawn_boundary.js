const SPAWN_BOUNDARY_KEY = 'odd_spawn_boundary_level'
const SPAWN_BOUNDARY_CENTER_X = 'odd_spawn_boundary_center_x'
const SPAWN_BOUNDARY_CENTER_Z = 'odd_spawn_boundary_center_z'
const SPAWN_BOUNDARY_TIERS = {
  steam: 1,
  lv: 2,
  mv: 3,
  hv: 4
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

function drawSpawnBoundary(server, level, block = 'compactmachines:wall', replace = 'air') {
  const center = boundaryCenter(server)
  const minChunkX = center.x - level
  const maxChunkX = center.x + level
  const minChunkZ = center.z - level
  const maxChunkZ = center.z + level
  const minX = minChunkX * 16
  const maxX = (maxChunkX + 1) * 16 - 1
  const minZ = minChunkZ * 16
  const maxZ = (maxChunkZ + 1) * 16 - 1
  const bottom = server.overworld().getMinBuildHeight()
  const top = server.overworld().getMaxBuildHeight() - 1
  const fill = (x1, z1, x2, z2, placedBlock, replaceBlock) => {
    for (let y = bottom; y <= top; y += 200) {
      const endY = Math.min(y + 199, top)
      const replaceFilter = replaceBlock ? ` replace ${replaceBlock}` : ''
      server.runCommandSilent(
        `execute in minecraft:overworld run fill ${x1} ${y} ${z1} ${x2} ${endY} ${z2} ${placedBlock}${replaceFilter}`
      )
    }
  }
  const wall = (radius, placedBlock, replaceBlock) => {
    const oldMinX = (center.x - radius) * 16
    const oldMaxX = (center.x + radius + 1) * 16 - 1
    const oldMinZ = (center.z - radius) * 16
    const oldMaxZ = (center.z + radius + 1) * 16 - 1
    fill(oldMinX - 1, oldMinZ - 1, oldMinX - 1, oldMaxZ + 1, placedBlock, replaceBlock)
    fill(oldMaxX + 1, oldMinZ - 1, oldMaxX + 1, oldMaxZ + 1, placedBlock, replaceBlock)
    fill(oldMinX, oldMinZ - 1, oldMaxX, oldMinZ - 1, placedBlock, replaceBlock)
    fill(oldMinX, oldMaxZ + 1, oldMaxX, oldMaxZ + 1, placedBlock, replaceBlock)
  }

  wall(level, block, replace)
}

function advanceSpawnBoundary(server, tier) {
  const target = SPAWN_BOUNDARY_TIERS[tier]
  if (!target) return false
  const data = server.persistentData
  const current = data.getInt(SPAWN_BOUNDARY_KEY)
  if (target <= current) return false
  drawSpawnBoundary(server, current, 'air', 'compactmachines:wall')
  data.putInt(SPAWN_BOUNDARY_KEY, target)
  drawSpawnBoundary(server, target)
  return true
}

function isInsideSpawnBoundary(server, pos) {
  const center = boundaryCenter(server)
  const radius = server.persistentData.getInt(SPAWN_BOUNDARY_KEY)
  return Math.abs(Math.floor(pos.x / 16) - center.x) <= radius
    && Math.abs(Math.floor(pos.z / 16) - center.z) <= radius
}

PlayerEvents.loggedIn(event => {
  const server = event.player.server
  drawSpawnBoundary(server, server.persistentData.getInt(SPAWN_BOUNDARY_KEY))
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
})

BlockEvents.placed(event => {
  if (String(event.level.dimension) !== 'minecraft:overworld') return
  if (!event.player || event.player.isCreative()) return
  if (!isInsideSpawnBoundary(event.player.server, event.block.pos)) event.cancel()
})

BlockEvents.broken(event => {
  if (String(event.level.dimension) !== 'minecraft:overworld') return
  if (!event.player) return
  if (!isInsideSpawnBoundary(event.player.server, event.block.pos)
    || event.block.id === 'compactmachines:wall') event.cancel()
})
