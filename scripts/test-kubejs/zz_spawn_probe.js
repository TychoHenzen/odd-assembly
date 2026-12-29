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

function startProbe(player) {
    probeState.player = playerUuid(player);
    probeState.deadline = Date.now() + 180000;
    probeState.phase = 'inside';
    probeState.pad = global.oddSpawnProbePad.seed(player, null);
}

function checkInside(player) {
    global.oddSpawnProbePad.verify(player, probeState.pad, 'inside');
    probeState.phase = 'outside';
    probeState.pad = global.oddSpawnProbePad.seed(player, probeState.pad);
}

function stageQuest(player, id) {
    // Change completion, never grant rewards or expand the footprint.
    const command = 'ftbquests change_progress OddTester complete ' + id;
    player.server.runCommandSilent(command);
}

function checkOutside(player) {
    global.oddSpawnProbePad.verify(player, probeState.pad, 'outside');
    probeState.phase = 'steam';
    stageQuest(player, '7EBF0F45DD8AC3F1');
}

function stageLv(player) {
    probeState.phase = 'done';
    stageQuest(player, '63AAA4E5929974CF');
}

const probeStages = {
    'start:start': startProbe,
    'inside:inside-done': checkInside,
    'outside:outside-done': checkOutside,
    'steam:steam-done': stageLv,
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
    advance(player);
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
