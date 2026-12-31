// Read-only game snapshots; never change controller state or supply materials.
global.oddEvFormationSnapshot = (function() {
  function log(ctx, phase, detail) {
    console.info(`ODD_EV_FORM_DIAG ${ctx.target} ${phase} ${detail}`)
  }
  function itemCount(counts, stack) {
    var countCraft = global.oddEvCraft
    if (!countCraft.empty(stack)) {
      var item = countCraft.id(stack)
      counts[item] = (counts[item] || 0) + countCraft.count(stack)
    }
  }
  function inventory(ctx, phase) {
    var invCraft = global.oddEvCraft, invCounts = {}
    var inv = invCraft.inventory(ctx.fake)
    for (var invIndex = 0; invIndex < 36; ++invIndex) {
      var invStack = invCraft.call(inv, ['getItem', 'm_8020_'], [invIndex])
      itemCount(invCounts, invStack)
    }
    log(ctx, phase, 'inventory=' + JSON.stringify(invCounts))
    var Caps = Java.loadClass(
      'net.minecraftforge.common.capabilities.ForgeCapabilities')
    var handler = ctx.fake.getCapability(Caps.ITEM_HANDLER)
    log(ctx, phase, 'itemHandlerPresent=' + handler.isPresent())
  }
  function preview(ctx, phase) {
    var previewCounts = {}, previewBlocks = ctx.blocks
    for (var pi = 0; pi < previewBlocks.length; ++pi) {
      for (var pj = 0; pj < previewBlocks[pi].length; ++pj) {
        previewRow(previewCounts, previewBlocks[pi][pj])
      }
    }
    log(ctx, phase, 'preview=' + JSON.stringify(previewCounts))
  }
  function previewRow(counts, row) {
    for (var pk = 0; pk < row.length; ++pk) {
      if (row[pk] !== null) itemCount(counts, row[pk].getItemStackForm())
    }
  }
  function shell(ctx, phase) {
    var shellLevel = ctx.machine.getLevel(), shellPos = ctx.machine.getPos()
    var x0 = shellPos.x - 4, filled = 0
    log(ctx, phase, `shell x=${x0}..${x0 + 8}; omitted rows are all air`)
    for (var sy = shellPos.y - 4; sy <= shellPos.y + 4; ++sy) {
      for (var sz = shellPos.z - 4; sz <= shellPos.z + 4; ++sz) {
        var shellRow = readRow(shellLevel, x0, [sy, sz])
        if (shellRow.count > 0) {
          filled += shellRow.count
          log(ctx, phase, `y=${sy} z=${sz} ${shellRow.ids.join(' ')}`)
        }
      }
    }
    log(ctx, phase, `shellNonAir=${filled}/729`)
  }
  function readRow(level, x0, yz) {
    var ids = [], count = 0
    for (var sx = x0; sx <= x0 + 8; ++sx) {
      var block = String(level.getBlock(sx, yz[0], yz[1]).id)
      if (block === 'minecraft:air') { ids.push('.') }
      else { ids.push(block); ++count }
    }
    return { ids: ids, count: count }
  }
  function nativeStatus(ctx, phase) {
    var nativeState = ctx.machine.getMultiblockState()
    var nativeError = nativeState.error
    log(ctx, phase, `isFormed=${ctx.machine.isFormed()} hasError=` +
      nativeState.hasError())
    if (nativeError !== null && nativeError !== undefined) {
      var errorPos = nativeError.getPos()
      var errorAt = errorPos === null ? 'none' :
        `${errorPos.x} ${errorPos.y} ${errorPos.z}`
      log(ctx, phase, `nativeErrorAt=${errorAt} ` +
        String(nativeError.getErrorInfo().getString()))
    }
  }
  return { inventory: inventory, preview: preview, shell: shell,
    nativeStatus: nativeStatus, log: log }
})()
