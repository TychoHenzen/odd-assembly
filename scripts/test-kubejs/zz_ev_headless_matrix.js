// Native AE2 crafting service on a real formed ExtendedAE matrix and storage cell.
global.oddEvHeadlessMatrix = (() => {
  var state = null
  function need(ok, message) { global.oddEvFactorySite.require(ok, message) }
  function site() { return global.oddEvHeadlessMatrixSite }
  function cls(name) { return Java.loadClass(name) }
  function start(server) {
    need(!state, 'Matrix probe active'); site().setup(server); state = {age: 0, phase: 'forming'}
  }
  function ready(server) {
    var pattern = site().pattern(server), crafter = site().crafter(server), drive = site().drive(server)
    if (!formedPair(pattern, crafter)) return
    var grid = gridReady(pattern, crafter, drive)
    if (!grid) return
    global.oddEvHeadlessMatrixPatterns.install(server, pattern)
    var remainder = drive.getInternalInventory().insertItem(0, Item.of('ae2:item_storage_cell_1k'), false)
    need(global.oddEvCraft.empty(remainder), 'Matrix backing cell refused')
    state.grid = grid; state.drive = drive; state.pattern = pattern; state.crafter = crafter; state.phase = 'advertise'
    state.planks = global.oddEvHeadlessMatrixPatterns.key('minecraft:oak_planks')
    state.output = global.oddEvHeadlessMatrixPatterns.key('minecraft:crafting_table')
    console.info('ODD_EV_HEADLESS MATRIX_FORMED_ACTIVE_GRID')
  }
  function formedPair(pattern, crafter) {
    if (!pattern || !pattern.isFormed()) return false
    var formed = crafter.isFormed();
    return pattern.isActive() && formed
  }
  function gridReady(pattern, crafter, drive) {
    var cluster = pattern.getCluster(), grid = pattern.getGrid()
    if (!grid || !activeCluster(cluster)) return null
    need(crafter.getCluster().equals(cluster), 'Wrong native matrix cluster')
    need(cluster.getSpeedCore() === 1, 'Wrong native matrix speed core')
    if (!driveConnected(drive, grid)) return null
    return grid.getCraftingService().getCpus().isEmpty() ? null : grid
  }
  function driveConnected(drive, grid) {
    var driveNode = drive.getMainNode().getNode()
    if (!driveNode || !driveNode.isActive()) return false
    need(driveNode.getGrid().equals(grid), 'Matrix/drive not on same grid'); return true
  }
  function activeCluster(cluster) { return cluster && cluster.getNode() && cluster.getNode().isActive() }
  function count(key) { return Number(state.drive.getCellInventory(0).getAvailableStacks().get(key)) }
  function request(server) {
    var service = state.grid.getCraftingService()
    if (!service.isCraftable(state.output)) return
    need(service.getCraftingFor(state.output).size() === 1 && state.pattern.getAvailablePatterns().size() === 1,
      'Matrix has another possible crafting provider')
    state.source = cls('appeng.api.networking.security.IActionSource').empty()
    var source = state.source, node = state.pattern.getCluster().getNode()
    var requester = new JavaAdapter(cls('appeng.api.networking.crafting.ICraftingSimulationRequester'), {
      getActionSource: function() { return source }, getGridNode: function() { return node },
    })
    var storage = state.grid.getStorageService().getInventory(), action = cls('appeng.api.config.Actionable').MODULATE
    need(Number(storage.insert(state.planks, 4, action, source)) === 4 &&
      count(state.planks) === 4 && count(state.output) === 0,
      'Native matrix input was not banked')
    state.future = service.beginCraftingCalculation(server.overworld(), requester, state.output, 1,
      cls('appeng.api.networking.crafting.CalculationStrategy').REPORT_MISSING_ITEMS)
    state.phase = 'plan'
  }
  function submit() {
    if (!state.future.isDone()) return
    var plan = state.future.get()
    need(plan && !plan.simulation() && Number(plan.usedItems().get(state.planks)) === 4 &&
      plan.patternTimes().size() === 1,
      'Native crafting plan did not consume four planks in one pattern')
    var result = state.grid.getCraftingService().submitJob(plan, null, null, false, state.source)
    need(result.successful(), 'Native crafting service rejected job: ' + result.errorCode())
    state.phase = 'craft'
  }
  function observe() {
    need(state.pattern.isFormed() && state.pattern.getGrid().equals(state.grid),
      'Native matrix changed during crafting')
    if (state.crafter.usedThread() > 0) state.nativeCrafterObserved = true
    if (count(state.output) !== 1) return
    need(count(state.planks) === 0 && state.nativeCrafterObserved, 'Native matrix output lacked exact craft provenance')
    console.info('ODD_EV_HEADLESS MATRIX_NATIVE_CRAFT input=4 output=1 banked=1')
    state.phase = 'done'
  }
  function tick(server) {
    if (!state || state.phase === 'done') return
    need(++state.age <= 1200, 'Native matrix timed out ' + state.phase)
    var stages = {forming: ready, advertise: request, plan: submit, craft: observe}
    stages[state.phase](server)
  }
  return {start: start, tick: tick, done: () => state && state.phase === 'done'}
})()
