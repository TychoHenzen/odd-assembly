(() => {
const expected = {
    '516C151CB81E4F57': [],
    '729075698835D43F': ['516C151CB81E4F57'],
    '72838FBE14CE6AC0': ['516C151CB81E4F57', '729075698835D43F'],
    '2072831FB5BBC33A': ['72838FBE14CE6AC0'],
};

function localDependencies(quest) {
    const ids = [];
    const it = quest.streamDependencies().iterator();
    let dep;
    while (it.hasNext()) {
        dep = String(it.next().getCodeString());
        if (Object.prototype.hasOwnProperty.call(expected, dep)) ids.push(dep);
    }
    return ids.sort();
}

function inPanel(button, panel) {
    const x = Number(button.getX()) - Number(panel.getScrollX());
    const y = Number(button.getY()) - Number(panel.getScrollY());
    return x >= 0 && y >= 0 &&
        x + Number(button.getWidth()) <= Number(panel.width) &&
        y + Number(button.getHeight()) <= Number(panel.height);
}

function verifyButton(button, panel) {
    const quest = global.oddBook.quest(button);
    const id = String(quest.getCodeString());
    const want = expected[id];
    if (!want) throw new Error('unexpected EV quest ' + id);
    if (String(button.shouldDraw()) !== 'true' || !inPanel(button, panel)) {
        throw new Error('EV quest not fully visible ' + id);
    }
    if (String(button.isMouseOver()) !== 'false' ||
        String(quest.shouldHideDependencyLines()) !== 'false' ||
        String(quest.shouldHideDependentLines()) !== 'false') {
        throw new Error('hover or hidden EV dependency ' + id);
    }
    const deps = localDependencies(quest);
    if (deps.join(',') !== want.slice().sort().join(',')) {
        throw new Error('EV prerequisites changed ' + id + ': ' + deps);
    }
    return id;
}

function verify(screen, file) {
    if (Number(screen.getZoom()) !== 16 || screen.getViewedQuest() ||
        Number(screen.getSelectedQuests().size()) !== 0 ||
        String(file.canEdit()) !== 'false') {
        throw new Error('EV book is not in normal, unselected, non-edit view');
    }
    const buttons = global.oddBook.buttons(screen);
    const seen = buttons.map(button => verifyButton(button, screen.questPanel));
    if (seen.length !== 4 || new Set(seen).size !== 4) {
        throw new Error('expected exactly four EV quest buttons');
    }
    console.info('ODD_QUEST_FRAMES EV NORMAL zoom=16 quests=4 links=4 no-hover');
}

global.oddEv = {verify: verify};
})();
