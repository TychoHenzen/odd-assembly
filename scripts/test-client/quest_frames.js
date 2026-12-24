// Test-only client script. scripts/test-client.ps1 -QuestFrames <folder> copies
// it, quest_book.js and quest_mouse.js into .run/client/kubejs/client_scripts
// for one run and removes them, so they never ship (scripts/ is not packed).
// Once the world has loaded it opens the FTB Quests book on the Steam, MV and
// AE2 chapters and saves a screenshot of each. Then it moves the game's mouse
// over MV Assembler and saves a fourth frame with the lines that the book
// hides until a quest is pointed at. Frames five and six show the HV chapter
// and the High Voltage shop. All of it happens inside the game. The
// line ODD_QUEST_FRAMES DONE or FAILED in logs/kubejs/client.log ends the run.

const Quests = Java.loadClass('dev.ftb.mods.ftbquests.client.ClientQuestFile');

const SETTLE = 2500;    // ms that the book gets to lay out before a frame
const WORLD_TICKS = 400, MAX_MS = 240000;
const SHOTS = [
    {name: 'odd-frame-1-steam.png', chapter: 'steam'},
    {name: 'odd-frame-2-mv.png', chapter: 'mv'},
    {name: 'odd-frame-3-ae2.png', chapter: 'ae2'},
    {name: 'odd-frame-4-mv-assembler-hover.png', chapter: 'mv',
        hover: 'MV Assembler'},
    {name: 'odd-frame-5-hv.png', chapter: 'hv'},
    {name: 'odd-frame-6-shop-hv.png', chapter: 'shop_hv'},
];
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
    book().shoot(shot.name, () => log('saved ' + shot.name));
    goTo('saved');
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
        state.book.addZoom(book().zoomSteps(state.book));
        state.book.questPanel.resetScroll();
        goTo('zoomed');
    },
    zoomed: (shot) => {
        if (!waited(SETTLE)) return;
        if (!shot.hover) return snap(shot);
        const button = book().find(state.book, shot.hover);
        if (!button) return finish('FAILED no quest ' + shot.hover);
        global.oddMouse.pointAt(state.book, button);
        goTo('hover');
    },
    hover: (shot) => {
        if (!waited(SETTLE)) return;
        const button = book().find(state.book, shot.hover);
        if (!button.isMouseOver()) return finish('FAILED mouse is elsewhere');
        snap(shot);
    },
    saved: () => {
        if (!waited(1500)) return;
        if (++state.index >= SHOTS.length) return finish('DONE');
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
    guarded(state.stage, SHOTS[state.index]);
}

ClientEvents.tick(tick);
