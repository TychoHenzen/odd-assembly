// Optional observations are isolated from real craft/placement/formation gates.
global.oddEvFormationDiag = (function() {
  var contexts = []
  function safe(ctx, phase, kind) {
    var snapshot = global.oddEvFormationSnapshot
    try { snapshot[kind](ctx, phase) }
    catch (snapshotError) {
      snapshot.log(ctx, phase, `${kind} unavailable: ${snapshotError}`)
    }
  }
  function reset() { contexts = [] }
  function before(ctx) {
    contexts.push(ctx)
    safe(ctx, 'before', 'preview')
    safe(ctx, 'before', 'inventory')
    safe(ctx, 'before', 'shell')
  }
  function after(ctx) {
    safe(ctx, 'after', 'inventory')
    safe(ctx, 'after', 'shell')
    safe(ctx, 'after', 'nativeStatus')
  }
  function states(pending) {
    var currentStates = []
    for (var stateIndex = 0; stateIndex < pending.length; ++stateIndex) {
      currentStates.push(pending[stateIndex].isFormed())
    }
    return currentStates
  }
  function progress(tick, phase) {
    for (var ctxIndex = 0; ctxIndex < contexts.length; ++ctxIndex) {
      var currentCtx = contexts[ctxIndex]
      safe(currentCtx, `${phase}-${tick}`, 'nativeStatus')
    }
  }
  function waiting(tick) {
    if (tick === 20 || tick === 100) progress(tick, 'waiting')
  }
  function timeout(tick) {
    progress(tick, 'timeout')
    for (var timeoutIndex = 0; timeoutIndex < contexts.length; ++timeoutIndex) {
      var failedCtx = contexts[timeoutIndex]
      safe(failedCtx, 'timeout', 'inventory')
      safe(failedCtx, 'timeout', 'shell')
    }
  }
  return { reset: reset, before: before, after: after, states: states,
    waiting: waiting, timeout: timeout }
})()
