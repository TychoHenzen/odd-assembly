// Canary-only native quest verifier. Screenshot evidence is not accepted on
// callback alone: exact chapter data, draw/clip state and visibility are checked.
(() => {
function depsOf(quest) {
    const ids = [];
    const it = quest.streamDependencies().iterator();
    while (it.hasNext()) ids.push(String(it.next().getCodeString()));
    return ids.sort();
}

function inPanel(button, panel) {
    const x = Number(button.getX()) - Number(panel.getScrollX());
    const y = Number(button.getY()) - Number(panel.getScrollY());
    return x >= 0 && y >= 0 &&
        x + Number(button.getWidth()) <= Number(panel.width) &&
        y + Number(button.getHeight()) <= Number(panel.height);
}

function inspect(button, panel, expected) {
    const quest = global.oddBook.quest(button);
    const id = String(quest.getCodeString());
    const want = expected[id];
    if (!want) throw new Error('unexpected quest ' + id);
    if (String(button.shouldDraw()) !== 'true' || !inPanel(button, panel)) {
        throw new Error('quest not fully visible ' + id);
    }
    const hide = String(quest.shouldHideDependencyLines()) === 'true';
    if (String(button.isMouseOver()) !== 'false' || hide !== want[1] ||
        String(quest.shouldHideDependentLines()) !== 'false') {
        throw new Error('unexpected hover or visibility rule ' + id);
    }
    if (Number(quest.getX()) !== want[2] || Number(quest.getY()) !== want[3]) {
        throw new Error('quest position changed ' + id);
    }
    const deps = depsOf(quest);
    if (deps.join(',') !== want[0].join(',')) {
        throw new Error('prerequisites changed ' + id + ': ' + deps);
    }
    return {id: id, hide: hide, links: deps.filter(dep => expected[dep])};
}

function verify(screen, file, shot) {
    const zoom = Number(screen.getZoom());
    if ((shot.normal && zoom !== 16) || screen.getViewedQuest() ||
        Number(screen.getSelectedQuests().size()) !== 0 ||
        String(file.canEdit()) !== 'false') {
        throw new Error('quest book is not in requested unselected, non-edit view');
    }
    const expected = global.oddExpected[shot.chapter];
    const records = global.oddBook.buttons(screen)
        .map(button => inspect(button, screen.questPanel, expected));
    const seen = records.map(record => record.id);
    if (seen.length !== Object.keys(expected).length || new Set(seen).size !== seen.length) {
        throw new Error('quest identities not complete for ' + shot.chapter);
    }
    const total = records.reduce((sum, record) => sum + record.links.length, 0);
    const hidden = records.filter(record => record.hide);
    const hiddenCount = hidden.reduce((sum, record) => sum + record.links.length, 0);
    console.info('ODD_QUEST_FRAMES ' + shot.chapter + ' ' +
        (shot.normal ? 'NORMAL' : 'FIT') + ' zoom=' + zoom +
        ' quests=' + seen.length + ' local-links=' + total +
        ' visible=' + (total - hiddenCount) + ' hidden=' + hiddenCount +
        ' hidden-targets=' + hidden.map(record => record.id).join(',') + ' no-hover');
}
global.oddLayout = {verify: verify};
})();
