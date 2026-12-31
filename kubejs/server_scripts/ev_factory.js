// EV factory proof: observed input stock, native recipe and actual port-buffer drain.
// Do not credit an unobserved, disconnected or replaced controller attempt.
(() => {
  var QuestFile = Java.loadClass('dev.ftb.mods.ftbquests.quest.ServerQuestFile')
  var CustomTask = Java.loadClass('dev.ftb.mods.ftbquests.quest.task.CustomTask')
  var Check = Java.loadClass('dev.ftb.mods.ftbquests.quest.task.CustomTask$Check')
  var TeamData = Java.loadClass('dev.ftb.mods.ftbquests.quest.TeamData')
  var MetaMachine = Java.loadClass('com.gregtechceu.gtceu.api.machine.MetaMachine')
  var Controller = Java.loadClass('com.gregtechceu.gtceu.api.machine.feature.multiblock.IMultiController')
  var Part = Java.loadClass('com.gregtechceu.gtceu.api.machine.feature.multiblock.IMultiPart')
  var GridPort = Java.loadClass('com.gregtechceu.gtceu.integration.ae2.machine.feature.IGridConnectedMachine')
  var SlotList = Java.loadClass('com.gregtechceu.gtceu.integration.ae2.slot.IConfigurableSlotList')
  var KeyStorage = Java.loadClass('com.gregtechceu.gtceu.integration.ae2.utils.KeyStorage')
  var GTMaterials = Java.loadClass('com.gregtechceu.gtceu.common.data.GTMaterials')
  var GenericStack = Java.loadClass('appeng.api.stacks.GenericStack')
  var FakePlayer = Java.loadClass('net.minecraftforge.common.util.FakePlayer')
  var ItemStack = Java.loadClass('net.minecraft.world.item.ItemStack')
  var ForgeRegistries = Java.loadClass('net.minecraftforge.registries.ForgeRegistries')
  var ResourceLocation = Java.loadClass('net.minecraft.resources.ResourceLocation')
  var TASK = '27A216D3E970F6C3'
  var EBF = 'gtceu:electric_blast_furnace'
  var RECIPE = EBF + '/titanium_trifluoride_separation'
  var keys = null
  var bound = new (Java.loadClass('java.util.IdentityHashMap'))()
  var bindTicks = 0
  var tracked = new Map()
  var earned = new Set()

  function itemKey(id) {
    var item = ForgeRegistries.ITEMS.getValue(new ResourceLocation(id))
    return GenericStack.fromItemStack(new ItemStack(item, 1)).what()
  }

  function recipeKeys() {
    return {
      dust: itemKey('gtceu:titanium_trifluoride_dust'),
      hydrogen: GenericStack.fromFluidStack(GTMaterials.Hydrogen.getFluid(1000)).what(),
      titanium: itemKey('gtceu:hot_titanium_ingot'),
      acid: GenericStack.fromFluidStack(GTMaterials.HydrofluoricAcid.getFluid(1000)).what(),
    }
  }

  function bind() {
    var file = QuestFile.INSTANCE
    if (!file || file.isLoading()) return
    var iterator = file.getAllObjects().iterator()
    var task = null
    while (iterator.hasNext()) {
      var candidate = iterator.next()
      if (String(candidate.getCodeString()) !== TASK) continue
      if (task || !(candidate instanceof CustomTask)) return
      task = candidate
    }
    if (!task || bound.containsKey(task)) return
    task.setEnableButton(false)
    task.setMaxProgress(1)
    task.setCheckTimer(20)
    task.setCheck(new JavaAdapter(Check, {
      check: function(data, player) {
        var teamId = String(data.teamData().getTeamId())
        if (earned.has(teamId) && data.getProgress() < 1) {
          data.setProgress(1)
          earned.delete(teamId)
          console.info('ODD_EV_FACTORY CREDIT ' + teamId)
        }
      },
    }))
    bound.clear()
    bound.put(task, true)
    console.info('ODD_EV_FACTORY BOUND ' + TASK)
  }

  function machineController(machine) {
    if (machine instanceof Controller) return machine
    if (!(machine instanceof Part)) return null
    var choices = machine.getControllers().iterator()
    while (choices.hasNext()) {
      var candidate = choices.next().self()
      if (String(candidate.getDefinition().getId()) === EBF) return candidate
    }
    return null
  }

  function uuid(player) {
    return player.getClass().getMethod('m_20148_', []).invoke(player, [])
  }

  function onlineOwner(server, owner) {
    var players = server.players
    for (var playerIndex = 0; playerIndex < players.size(); playerIndex++) {
      var player = players.get(playerIndex)
      if (owner.equals(uuid(player))) return player
    }
    return null
  }

  function teamOf(player) {
    if (!player || player instanceof FakePlayer || player.isCreative() || player.isSpectator()) return null
    var data = TeamData.get(player)
    return data ? String(data.getTeamId()) : null
  }

  function discover(level, pos, player) {
    var team = teamOf(player)
    if (!team || !level.hasChunkAt(pos)) return
    var controller = machineController(MetaMachine.getMachine(level, pos))
    if (!controller || String(controller.getDefinition().getId()) !== EBF) return
    var owner = controller.getOwnerUUID()
    if (!owner || !owner.equals(uuid(player))) return
    var prior = tracked.get(team)
    if (prior && prior.pos.equals(controller.getPos()) && prior.level.equals(level)) return
    tracked.set(team, {level: level, pos: controller.getPos(), owner: owner, attempt: null})
  }

  function network(controller) {
    if (!controller.isFormed()) return null
    var parts = controller.getParts().iterator()
    var ports = {}
    var grid = null
    while (parts.hasNext()) {
      var part = parts.next().self()
      var id = String(part.getDefinition().getId())
      if (id.indexOf('gtceu:me_') !== 0 ||
          ['gtceu:me_input_bus', 'gtceu:me_output_bus', 'gtceu:me_input_hatch', 'gtceu:me_output_hatch'].indexOf(id) < 0) continue
      if (!(part instanceof GridPort) || ports[id] || !part.isOnline() ||
          part.getControllers().size() !== 1) return null
      var node = part.getMainNode().getNode()
      if (!node || !node.isActive()) return null
      var current = node.getGrid()
      if (!current || (grid && !grid.equals(current))) return null
      grid = current
      ports[id] = part
    }
    return Object.keys(ports).length === 4 ? {grid: grid, ports: ports} : null
  }

  function measureStock(port, key) {
    var traits = port.getTraits().iterator()
    var total = 0
    var found = 0
    while (traits.hasNext()) {
      var trait = traits.next()
      if (!(trait instanceof SlotList)) continue
      found++
      for (var stockIndex = 0; stockIndex < trait.getConfigurableSlots(); stockIndex++) {
        var stack = trait.getConfigurableSlot(stockIndex).getStock()
        if (stack && key.equals(stack.what())) total += Number(stack.amount())
      }
    }
    return found === 1 ? total : null
  }

  // The actual GT @Persisted KeyStorage is readable via LDLib's managed field
  // interface. Never mutate the buffer, field, or storage. Unknown shape fails closed.
  function measureBuffer(port, key) {
    var fields = port.getHolder().getRootStorage().getPersistedFields()
    var result = null
    for (var fieldIndex = 0; fieldIndex < fields.length; fieldIndex++) {
      var field = fields[fieldIndex]
      if (String(field.getKey().getName()) !== 'internalBuffer') continue
      var buffer = field.readRaw()
      if (result !== null || !(buffer instanceof KeyStorage)) return null
      result = Number(buffer.storage.getLong(key))
    }
    return result
  }

  function measure(connected) {
    var inventory = connected.grid.getStorageService().getInventory().getAvailableStacks()
    var ports = connected.ports
    var values = {
      dust: Number(inventory.get(keys.dust)),
      hydrogen: Number(inventory.get(keys.hydrogen)),
      titanium: Number(inventory.get(keys.titanium)),
      acid: Number(inventory.get(keys.acid)),
      stockDust: measureStock(ports['gtceu:me_input_bus'], keys.dust),
      stockHydrogen: measureStock(ports['gtceu:me_input_hatch'], keys.hydrogen),
      bufferTitanium: measureBuffer(ports['gtceu:me_output_bus'], keys.titanium),
      bufferAcid: measureBuffer(ports['gtceu:me_output_hatch'], keys.acid),
    }
    return Object.values(values).some(value => value === null || !Number.isSafeInteger(value)) ? null : values
  }

  function samePorts(a, b) {
    return a.grid.equals(b.grid) && Object.keys(a.ports).every(id => a.ports[id].equals(b.ports[id]))
  }

  function observe(server, team, trackedMachine) {
    var level = trackedMachine.level
    var pos = trackedMachine.pos
    var owner = onlineOwner(server, trackedMachine.owner)
    if (teamOf(owner) !== team || !level.hasChunkAt(pos)) {
      trackedMachine.attempt = null
      return
    }
    var controller = MetaMachine.getMachine(level, pos)
    if (!(controller instanceof Controller) || !trackedMachine.owner.equals(controller.getOwnerUUID())) {
      tracked.delete(team)
      return
    }
    var connected = network(controller)
    var values = connected ? measure(connected) : null
    if (!values) {
      trackedMachine.attempt = null
      return
    }
    var logic = controller.getRecipeLogic()
    var recipe = logic.getLastOriginRecipe()
    var running = logic.isWorking() && recipe && String(recipe.id) === RECIPE
    var attempt = trackedMachine.attempt
    if (attempt && (!samePorts(attempt.network, connected) || !attempt.controller.equals(controller))) attempt = null
    if (!attempt) {
      if (!logic.isWorking() && values.dust >= 4 && values.hydrogen >= 3000 &&
          values.stockDust === 0 && values.stockHydrogen === 0 &&
          values.bufferTitanium === 0 && values.bufferAcid === 0) {
        attempt = {network: connected, controller: controller, baseline: values, inputStocked: false,
          inputConsumed: false, itemPending: false, fluidPending: false,
          itemBanked: false, fluidBanked: false, age: 0}
      }
    } else if (++attempt.age > 2400 || (logic.isWorking() && !running)) {
      attempt = null
    } else {
      var complete = advance(attempt, values, running)
      if (attempt.invalid) attempt = null
      else if (complete) {
        earned.add(team)
        tracked.delete(team)
        console.info('ODD_EV_FACTORY BANKED item=1 fluid=3000')
      }
    }
    trackedMachine.attempt = earned.has(team) ? null : attempt
  }

  function advance(attempt, values, running) {
    var baseline = attempt.baseline
    // Input extraction from storage is observed before native stock consumption.
    if (!attempt.inputStocked && baseline.dust - values.dust === 4 &&
        baseline.hydrogen - values.hydrogen === 3000 && values.stockDust === 4 &&
        values.stockHydrogen === 3000) attempt.inputStocked = true
    if (attempt.inputStocked && running && values.stockDust === 0 && values.stockHydrogen === 0) {
      attempt.inputConsumed = true
    }
    if (!attempt.inputConsumed || attempt.invalid) return false
    // The two native buffers can flush independently on different ticks.
    if (values.bufferTitanium === 1 && values.titanium === baseline.titanium) attempt.itemPending = true
    if (values.bufferAcid === 3000 && values.acid === baseline.acid) attempt.fluidPending = true
    if (attempt.itemPending && !attempt.itemBanked && values.bufferTitanium === 0) {
      attempt.itemBanked = values.titanium - baseline.titanium === 1
      if (!attempt.itemBanked) attempt.invalid = true
    }
    if (attempt.fluidPending && !attempt.fluidBanked && values.bufferAcid === 0) {
      attempt.fluidBanked = values.acid - baseline.acid === 3000
      if (!attempt.fluidBanked) attempt.invalid = true
    }
    return !attempt.invalid && attempt.itemBanked && attempt.fluidBanked &&
      values.bufferTitanium === 0 && values.bufferAcid === 0 &&
      values.titanium - baseline.titanium === 1 && values.acid - baseline.acid === 3000
  }

  // Read-only native measurements for the disposable World fixture. The fixture
  // cannot access tracked teams, earned witnesses, or FTB progress setters.
  global.oddEvFactoryTelemetry = {
    connect: network,
    snapshot: measure,
    advance: advance,
  }

  BlockEvents.placed(event => discover(event.level, event.block.pos, event.player))
  BlockEvents.rightClicked(event => discover(event.level, event.block.pos, event.player))
  ServerEvents.tick(event => {
    if (!keys) {
      keys = recipeKeys()
      console.info('ODD_EV_FACTORY KEYS dust hydrogen hot_titanium hydrofluoric_acid')
    }
    if (++bindTicks % 20 === 0) bind()
    tracked.forEach((value, team) => observe(event.server, team, value))
  })
})()
