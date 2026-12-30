// Test-only client script. scripts/test-client.ps1 -QuestFrames <folder>
// copies it, quest_book.js, quest_mouse.js and quest_shots.js into
// .run/client/kubejs/client_scripts for one run and removes them, so they
// never ship (scripts/ is not packed). Once the world has loaded it opens the
// quest book on each chapter of quest_shots.js and saves a frame of each. A
// frame can have the mouse over a quest, which shows the lines that the book
// hides. ODD_QUEST_FRAMES DONE or FAILED in client.log ends the run.

const Quests = Java.loadClass('dev.ftb.mods.ftbquests.client.ClientQuestFile');
const SETTLE = 2500;    // ms that the book gets to lay out before a frame
const WORLD_TICKS = 400, MAX_MS = 240000;
const shots = () => global.oddShots;
const state = {joined: 0, started: 0, index: 0, stage: 'open', since: 0,
    book: null, done: false};
const book = () => global.oddBook;

const log = (text) => console.info('ODD_QUEST_FRAMES ' + text);
const waited = (ms) => Date.now() - state.since >= ms;

function finish(text) {
    state.done = true;
    log(text);
}

function goTo(stage) {
    state.stage = stage;
    state.since = Date.now();
}

function snap(shot) {
    goTo('capturing');
    book().shoot(shot.name, reply => {
        log('saved ' + shot.name + ': ' + String(reply));
        goTo('saved');
    });
}

const STAGES = {
    open: (shot) => {
        const chapter = book().chapter(Quests.INSTANCE, shot.chapter);
        if (!chapter) return finish('FAILED no chapter ' + shot.chapter);
        state.book = state.book || Quests.openGui();
        state.book.selectChapter(chapter);
        goTo('chosen');
    },
    chosen: (shot) => {
        if (!waited(SETTLE)) return;
        const shown = book().selected(state.book);
        if (shown !== shot.chapter) return finish('FAILED shows ' + shown);
        global.oddMouse.park();
        const zoom = Number(state.book.getZoom());
        const steps = shot.normal ? (16 - zoom) / 4 : book().zoomSteps(state.book);
        if (steps) state.book.addZoom(steps);
        state.book.questPanel.resetScroll();
        goTo('zoomed');
    },
    zoomed: (shot) => {
        if (!waited(SETTLE)) return;
        global.oddLayout.verify(state.book, Quests.INSTANCE, shot);
        snap(shot);
    },
    capturing: () => {
        if (waited(10000)) finish('FAILED screenshot callback timeout');
    },
    saved: () => {
        if (!waited(1500)) return;
        if (++state.index >= shots().length) return finish('DONE');
        goTo('open');
    },
};

function guarded(stage, shot) {
    try {
        STAGES[stage](shot);
    } catch (error) {
        finish('FAILED in ' + stage + ': ' + error);
    }
}

function ready() {
    if (state.done || !Client.player) return false;
    return ++state.joined >= WORLD_TICKS && Boolean(Quests.INSTANCE);
}

function tick() {
    if (!ready()) return;
    state.started = state.started || Date.now();
    if (Date.now() - state.started > MAX_MS) return finish('FAILED timeout');
    guarded(state.stage, shots()[state.index]);
}

ClientEvents.tick(tick);
