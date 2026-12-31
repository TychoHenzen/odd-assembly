// Hosted World fixture: infrastructure E2 only. No FTB task or team progress is granted.
(() => {
  var state = null
  const site = () => global.oddEvFactorySite
  const io = () => global.oddEvFactoryFixtureIO
  const probe = () => global.oddEvFactoryTelemetry
  function require(condition, message) { site().require(condition, message) }

  function begin(server) {
    site().shell(server)
    state = {phase: 'form', ticks: 0, age: 0, keys: io().keys()}
    console.info('ODD_EV_FACTORY_TEST BEGIN')
  }

  function next(phase) {
    state.phase = phase
    state.age = 0
  }

  function marker(name) { console.info('ODD_EV_FACTORY_TEST ' + name) }

  function formed(server, machine) {
    if (!machine || !machine.isFormed()) return
    machine.getRecipeLogic().setWorkingEnabled(false)
    marker('FORMED')
    next('disconnected')
  }

  function disconnected(server, machine) {
    if (state.age < 40) return
    require(probe().connect(machine) === null, 'Disconnected port appeared linked')
    require(!machine.getRecipeLogic().isWorking(), 'Disconnected machine started work')
    marker('DISCONNECTED_NEGATIVE')
    site().completeGrid(server)
    next('grid')
  }

  function grid(server, machine, connection) {
    if (!connection) return
    state.grid = connection.grid
    state.drive = site().drive(server)
    require(state.drive !== null, 'Missing backing drive')
    io().install(state.drive, io().newCells())
    next('manual')
  }

  function manual(machine, connection, values) {
    if (!values || state.age < 20) return
    require(values.stockDust === 0 && values.stockHydrogen === 0,
      'Unexpected stock before actual input')
    var blank = {baseline: values}
    io().insert(connection, state.keys.titanium, 1)
    io().insert(connection, state.keys.acid, 3000)
    var deposited = probe().snapshot(connection)
    require(deposited && deposited.titanium === values.titanium + 1 &&
      deposited.acid === values.acid + 3000, 'Manual test storage deposit missing')
    require(!probe().advance(blank, deposited, false), 'Manual output gave native witness')
    require(!machine.getRecipeLogic().isWorking(), 'Manual deposit started recipe')
    io().extract(connection, state.keys.titanium, 1)
    io().extract(connection, state.keys.acid, 3000)
    marker('MANUAL_DEPOSIT_NEGATIVE')
    io().stockTargets(connection, state.keys, 4, 3000)
    io().insert(connection, state.keys.dust, 4)
    machine.getRecipeLogic().setWorkingEnabled(true)
    next('partial')
  }

  function partial(machine, connection, values) {
    require(!machine.getRecipeLogic().isWorking(), 'Missing hydrogen started recipe')
    if (!values || values.stockDust !== 4 || state.age < 60) return
    require(values.stockHydrogen === 0 && values.bufferTitanium === 0 && values.bufferAcid === 0,
      'Missing hydrogen produced an output')
    marker('MISSING_HYDROGEN_NEGATIVE')
    machine.getRecipeLogic().setWorkingEnabled(false)
    io().stockTargets(connection, state.keys, 0, 0)
    next('return_stock')
  }

  function returnStock(connection, values) {
    if (!values || values.stockDust !== 0 || values.dust !== 4) return
    io().insert(connection, state.keys.hydrogen, 3000)
    next('baseline')
  }

  function baseline(connection, values) {
    if (!values || values.dust !== 4 || values.hydrogen !== 3000) return
    require(values.stockDust === 0 && values.stockHydrogen === 0 &&
      values.bufferTitanium === 0 && values.bufferAcid === 0 &&
      values.titanium === 0 && values.acid === 0, 'Baseline not empty')
    require(io().cellCount(state.drive, 0, state.keys.dust) === 4 &&
      io().cellCount(state.drive, 1, state.keys.hydrogen) === 3000, 'Inputs not in actual backing cells')
    state.attempt = {baseline: values}
    io().stockTargets(connection, state.keys, 4, 3000)
    next('stock')
  }

  function stock(machine, values) {
    if (!values) return
    require(!probe().advance(state.attempt, values, false), 'Credit before native craft')
    if (!state.attempt.inputStocked) return
    require(values.dust === 0 && values.hydrogen === 0, 'Actual network debit missing')
    require(io().cellCount(state.drive, 0, state.keys.dust) === 0 &&
      io().cellCount(state.drive, 1, state.keys.hydrogen) === 0, 'Backing cells did not debit')
    marker('STOCK_FROM_ME dust=4 hydrogen=3000')
    // Remove the real now-empty cells, not the grid. Restore these same objects later.
    state.cells = io().remove(state.drive)
    machine.getRecipeLogic().setWorkingEnabled(true)
    next('craft')
  }

  function recipeRunning(machine) {
    var logic = machine.getRecipeLogic()
    var recipe = logic.getLastOriginRecipe()
    return logic.isWorking() && recipe &&
      String(recipe.id) === 'gtceu:electric_blast_furnace/titanium_trifluoride_separation'
  }

  function craft(machine, values) {
    if (!values) return
    var nativeRunning = recipeRunning(machine)
    require(!probe().advance(state.attempt, values, nativeRunning), 'Credit with no output cells')
    if (nativeRunning && state.attempt.inputConsumed && !state.started) {
      state.started = true
      marker('NATIVE_INPUT_CONSUMED dust=4 hydrogen=3000')
    }
    if (values.bufferTitanium !== 1 || values.bufferAcid !== 3000) return
    require(state.started && state.attempt.itemPending && state.attempt.fluidPending,
      'Unmatched output buffers')
    require(values.titanium === 0 && values.acid === 0, 'Banked without cells')
    marker('NATIVE_OUTPUT_PENDING item=1 fluid=3000')
    next('blocked')
  }

  function blocked(values) {
    if (!values) return
    require(values.bufferTitanium === 1 && values.bufferAcid === 3000 &&
      values.titanium === 0 && values.acid === 0, 'Blocked storage did not retain outputs')
    require(!probe().advance(state.attempt, values, false), 'Credit while outputs pending')
    if (state.age < 40) return
    marker('NO_RECEIPT_NEGATIVE')
    io().install(state.drive, state.cells)
    next('bank')
  }

  function bank(values) {
    if (!values || !probe().advance(state.attempt, values, false)) return
    require(io().cellCount(state.drive, 0, state.keys.titanium) === 1 &&
      io().cellCount(state.drive, 1, state.keys.acid) === 3000, 'Backing cell receipt missing')
    marker('BANKED_IN_ACTUAL_CELLS item=1 fluid=3000')
    next('once')
  }

  function firstOnce(machine, connection, values) {
    if (state.age < 60) return
    require(values && values.titanium === 1 && values.acid === 3000 &&
      !machine.getRecipeLogic().isWorking(), 'Unexpected duplicate native batch')
    marker('ONE_BATCH')
    // Keep the original cells and banked products connected and untouched.
    machine.getRecipeLogic().setWorkingEnabled(false)
    io().stockTargets(connection, state.keys, 0, 0)
    io().insert(connection, state.keys.dust, 4)
    io().insert(connection, state.keys.hydrogen, 3000)
    next('ordinary_baseline')
  }

  function ordinaryBaseline(connection, values) {
    if (!values || values.dust !== 4 || values.hydrogen !== 3000) return
    require(values.titanium === 1 && values.acid === 3000 &&
      values.stockDust === 0 && values.stockHydrogen === 0 &&
      values.bufferTitanium === 0 && values.bufferAcid === 0,
    'Connected-cell ordinary baseline changed')
    require(io().cellCount(state.drive, 0, state.keys.dust) === 4 &&
      io().cellCount(state.drive, 1, state.keys.hydrogen) === 3000,
    'Ordinary inputs missing in connected cells')
    state.attempt = {baseline: values}
    state.ordinary = {itemTick: null, fluidTick: null, bothTick: null, started: false, finished: false}
    io().stockTargets(connection, state.keys, 4, 3000)
    next('ordinary_stock')
  }

  function ordinaryStock(machine, values) {
    if (!values) return
    require(!probe().advance(state.attempt, values, false), 'Ordinary credit before recipe')
    if (!state.attempt.inputStocked) return
    require(io().cellCount(state.drive, 0, state.keys.dust) === 0 &&
      io().cellCount(state.drive, 1, state.keys.hydrogen) === 0, 'Ordinary native debit missing')
    marker('ORDINARY_STOCK_FROM_ME dust=4 hydrogen=3000')
    // No cell removal, output setup, or storage capacity manipulation in this batch.
    machine.getRecipeLogic().setWorkingEnabled(true)
    next('ordinary_craft')
  }

  function ordinaryReceipts(values) {
    var receipt = state.ordinary
    var itemDelta = values.titanium - 1
    var fluidDelta = values.acid - 3000
    require(itemDelta >= 0 && itemDelta <= 1 && fluidDelta >= 0 && fluidDelta <= 3000,
      'Unexpected ordinary batch storage delta')
    if (itemDelta === 1 && receipt.itemTick === null) {
      require(io().cellCount(state.drive, 0, state.keys.titanium) === 2,
        'Ordinary item backing cell receipt missing')
      receipt.itemTick = state.age
      marker('ORDINARY_ITEM_RECEIPT delta=1 tick=' + receipt.itemTick)
    }
    if (fluidDelta === 3000 && receipt.fluidTick === null) {
      require(io().cellCount(state.drive, 1, state.keys.acid) === 6000,
        'Ordinary fluid backing cell receipt missing')
      receipt.fluidTick = state.age
      marker('ORDINARY_FLUID_RECEIPT delta=3000 tick=' + receipt.fluidTick)
    }
    if (receipt.itemTick !== null && receipt.fluidTick !== null && receipt.bothTick === null) {
      receipt.bothTick = state.age
    }
  }

  function ordinaryCraft(machine, values) {
    if (!values) return
    var nativeRunning = recipeRunning(machine)
    var complete = probe().advance(state.attempt, values, nativeRunning)
    if (nativeRunning && state.attempt.inputConsumed && !state.ordinary.started) {
      state.ordinary.started = true
      marker('ORDINARY_NATIVE_INPUT_CONSUMED dust=4 hydrogen=3000')
    }
    var receipt = state.ordinary
    if (receipt.started && !machine.getRecipeLogic().isWorking() && !receipt.finished) {
      receipt.finished = true
      marker('ORDINARY_NATIVE_FINISH tick=' + state.age)
    }
    // Confirm both real mounted cells remain present for every observed tick.
    io().cellCount(state.drive, 0, state.keys.titanium)
    io().cellCount(state.drive, 1, state.keys.acid)
    ordinaryReceipts(values)
    if (receipt.bothTick !== null && !complete && state.age - receipt.bothTick >= 20) {
      throw 'ORDINARY_WITNESS_MISSED actual receipts itemTick=' + receipt.itemTick +
        ' fluidTick=' + receipt.fluidTick + ' itemPending=' + state.attempt.itemPending +
        ' fluidPending=' + state.attempt.fluidPending
    }
    if (!complete || !receipt.finished) return
    require(receipt.started && receipt.itemTick !== null && receipt.fluidTick !== null &&
      state.attempt.itemBanked && state.attempt.fluidBanked, 'Ordinary witness not native')
    marker('ORDINARY_WITNESS item=1 fluid=3000')
    next('ordinary_once')
  }

  function ordinaryOnce(machine, values) {
    if (state.age < 60) return
    require(values && values.titanium === 2 && values.acid === 6000 &&
      !machine.getRecipeLogic().isWorking(), 'Unexpected duplicate ordinary batch')
    require(io().cellCount(state.drive, 0, state.keys.titanium) === 2 &&
      io().cellCount(state.drive, 1, state.keys.acid) === 6000, 'Final actual cell totals changed')
    marker('ORDINARY_ONE_BATCH')
    marker('DONE')
    state = null
  }

  function tick(server) {
    require(++state.ticks < 3800, 'Timed out EV factory phase ' + state.phase)
    state.age++
    var machine = site().machine(server)
    if (state.phase === 'form') return formed(server, machine)
    if (state.phase === 'disconnected') return disconnected(server, machine)
    var connection = probe().connect(machine)
    if (state.phase === 'grid') return grid(server, machine, connection)
    require(connection && connection.grid.equals(state.grid), 'Actual ME grid changed')
    io().supplyPower(server)
    var values = probe().snapshot(connection)
    var phase = state.phase
    if (phase === 'manual') return manual(machine, connection, values)
    if (phase === 'partial') return partial(machine, connection, values)
    if (phase === 'return_stock') return returnStock(connection, values)
    if (phase === 'baseline') return baseline(connection, values)
    if (phase === 'stock') return stock(machine, values)
    if (phase === 'craft') return craft(machine, values)
    if (phase === 'blocked') return blocked(values)
    if (phase === 'bank') return bank(values)
    if (phase === 'once') return firstOnce(machine, connection, values)
    if (phase === 'ordinary_baseline') return ordinaryBaseline(connection, values)
    if (phase === 'ordinary_stock') return ordinaryStock(machine, values)
    if (phase === 'ordinary_craft') return ordinaryCraft(machine, values)
    if (phase === 'ordinary_once') return ordinaryOnce(machine, values)
    throw 'Unknown EV factory phase ' + phase
  }

  ServerEvents.commandRegistry(event => {
    event.register(event.commands.literal('odd_test_ev_factory')
      .requires(source => source.hasPermission(2)).executes(context => {
        try {
          require(state === null, 'EV factory test already running')
          begin(context.source.server)
          return 1
        } catch (error) {
          state = null
          console.error('ODD_EV_FACTORY_TEST FAIL ' + error)
          return 0
        }
      }))
  })
  ServerEvents.tick(event => {
    if (!state) return
    try { tick(event.server) } catch (error) {
      state = null
      console.error('ODD_EV_FACTORY_TEST FAIL ' + error)
    }
  })
})()
