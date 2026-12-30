// Hosted-only fixture for test-spawn-boundary.ps1; not part of the pack.
const probeChannel = 'odd_spawn_probe';
const probeState = {phase: 'start', player: null, deadline: 0, pad: null};

function probeEnabled() {
    try {
        return String(JsonIO.readString('odd-spawn-probe.json')) ===
            JSON.stringify('odd-spawn-probe-v1');
    } catch (error) {
        console.info('ODD_SPAWN_PROBE TRACE enable marker error ' + error);
        return false;
    }
}

global.oddSpawnProbeEnabled = probeEnabled;

function playerUuid(player) {
    // Entity#getUUID's inherited Mojang alias is absent on ServerPlayer.
    const getter = player.getClass().getMethod('m_20148_', []);
    return String(getter.invoke(player, []));
}

const preservation = () => global.oddSpawnPreservation;

function startProbe(player) {
    probeState.player = playerUuid(player);
    probeState.deadline = Date.now() + 300000;
    probeState.preservation = preservation().snapshot(player);
    probeState.phase = 'inside';
    probeState.pad = global.oddSpawnProbePad.seed(player, null, 'inside');
}

function checkInside(player) {
    global.oddSpawnProbePad.verify(player, probeState.pad, 'inside');
    probeState.phase = 'outside';
    const previous = probeState.pad;
    probeState.pad = global.oddSpawnProbePad.seed(player, previous, 'outside');
}

function checkOutside(player) {
    global.oddSpawnProbePad.verify(player, probeState.pad, 'outside');
    probeState.phase = 'steam';
    preservation().stageQuest(player, '7EBF0F45DD8AC3F1');
}

const probeStages = {
    'start:start': startProbe,
    'inside:inside-done': checkInside,
    'outside:outside-done': checkOutside,
    'steam:steam-done': (p, state) => preservation().steam(p, state),
    'former:former-placed': (p, state) => preservation().permit(p, state),
    'former-mine:former-done': (p, state) => preservation().lv(p, state),
    'lv:lv-done': (p, state) => preservation().checkLv(p, state),
    'mv:mv-done': (p, state) => global.oddSpawnLate.mv(p, state),
    'hv:hv-done': (p, state) => global.oddSpawnLate.hv(p, state),
    'ev:ev-first-steel': (p, state) => global.oddSpawnLate.first(p, state, 'steel'),
    'ev:ev-first-aluminium': (p, state) => global.oddSpawnLate.first(p, state, 'aluminium'),
    'ev-second:ev-done': (p, state) => global.oddSpawnLate.ev(p, state),
    'ev-former:former-placed': (p, state) => global.oddSpawnLate.permit(p, state),
    'ev-former-mine:former-done': (p, state) => global.oddSpawnLate.finish(p, state),
};

function survivalPlayer(player) {
    return !player.hasPermissions(2) &&
        !player.isCreative() && !player.isSpectator();
}

function acceptProbe(player) {
    if (!player || String(player.name.string) !== 'OddTester') return false;
    return survivalPlayer(player);
}

function isOwner(player) {
    return !probeState.player || probeState.player === playerUuid(player);
}

function advanceProbe(player, stage) {
    if (probeState.deadline && Date.now() > probeState.deadline) {
        throw new Error('spawn probe timed out');
    }
    const advance = probeStages[probeState.phase + ':' + stage];
    if (!advance) throw new Error('unexpected probe stage: ' + stage);
    advance(player, probeState);
}

NetworkEvents.dataReceived(probeChannel, event => {
    const player = event.player;
    if (!acceptProbe(player)) return;
    const stage = String(event.data.getString('stage'));
    try {
        if (!isOwner(player)) return;
        if (stage === 'survey') return global.oddSpawnProbeSurvey(player);
        if (!probeEnabled()) throw new Error('test fixture is not enabled');
        advanceProbe(player, stage);
    } catch (error) {
        probeState.phase = 'failed';
        console.error('ODD_SPAWN_PROBE FAILED ' + error);
        player.sendData(probeChannel, {stage: 'failed'});
    }
});
