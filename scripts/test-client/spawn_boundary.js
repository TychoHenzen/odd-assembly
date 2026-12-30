// Test-only orchestration for test-spawn-boundary.ps1.
const probeChannel = 'odd_spawn_probe';
const state = {ticks: 0, failed: false, started: false};

function log(message) {
    console.info('ODD_SPAWN_BOUNDARY ' + message);
}

function send(player, stage) {
    player.sendData(probeChannel, {stage: stage});
}

function fail(error) {
    state.failed = true;
    log('FAILED ' + error);
}

global.oddSpawnClient = {
    log: log, send: send, ticks: () => state.ticks,
};

NetworkEvents.dataReceived(probeChannel, event => {
    const stage = String(event.data.getString('stage'));
    if (stage === 'failed') return fail('server refused the probe stage');
    if (stage === 'ev-first-verified') return global.oddSpawnRewards.firstVerified(event.data);
    if (stage === 'restart-origin') {
        return global.oddSpawnRestart.receive(event.data);
    }
    if (stage === 'origin') {
        return global.oddSpawnGeometry.useServerOrigin(event.data);
    }
    if (stage === 'world-checked') return log('DONE 1 to 9 to 25 to 49 to 81 to 121 via claims');
    if (['inside', 'outside', 'former', 'former-mine'].includes(stage)) {
        global.oddSpawnActions.receive(stage, event.data);
    }
});

function start(player) {
    state.started = true;
    send(player, 'start');
}

function advance(player) {
    const restart = global.oddSpawnRestart;
    if (restart.requested()) return restart.advance(player, state.ticks);
    return advanceInitial(player);
}

function advanceInitial(player) {
    const views = global.oddSpawnViews, actions = global.oddSpawnActions;
    if (!views.done()) return views.advance(player, state.ticks);
    if (!state.started) return start(player);
    if (!actions.done() || actions.pending()) {
        return actions.advance(player, state.ticks);
    }
    global.oddSpawnRewards.advance(player);
}

function inspect(event) {
    if (state.ticks === 1) log('TRACE first in-world tick');
    if (state.ticks !== 200) return;
    global.oddSpawnGeometry.captureOrigin(event.getPlayer(), event.getLevel());
    send(event.getPlayer(), 'survey');
}

function surveyed() {
    if (global.oddSpawnGeometry.surveyed()) return true;
    if (state.ticks >= 360) fail('no authoritative origin from server');
    return false;
}

ClientEvents.tick(event => {
    if (state.failed) return;
    if (++state.ticks > 14000) return fail('spawn evidence timed out');
    try {
        inspect(event);
        if (state.ticks >= 200 && surveyed()) advance(event.getPlayer());
    } catch (error) {
        fail(error);
    }
});
