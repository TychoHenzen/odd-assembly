// FTB Library 2001.2.13 offsets child widgets only during draw. QuestScreen
// paints a 20px control strip on both sides; ChapterPanel overlays at z=300.
(() => {
const MARGIN = 8;
function area(screen) {
    const panel = screen.questPanel;
    if (String(panel.isOffset()) === 'true') throw new Error('viewport during draw');
    const chapter = global.oddBook.field(screen, 'chapterPanel');
    const left = Math.max(Number(panel.getX()), Number(chapter.getX()) +
        Number(chapter.getWidth()), Number(screen.getX()) + 20);
    const right = Math.min(Number(panel.getX()) + Number(panel.getWidth()),
        Number(screen.getX()) + Number(screen.getWidth()) - 20);
    return {left: left + MARGIN, right: right - MARGIN,
        top: Number(panel.getY()) + MARGIN,
        bottom: Number(panel.getY()) + Number(panel.getHeight()) - MARGIN};
}

function rect(button, panel) {
    // Widget.getPosX/Y are unscrolled local positions. FTB Panel.setOffset
    // uses Java (int)-scroll during rendering, so use the same truncation.
    const left = Number(panel.getX()) + Number(button.getPosX()) +
        Math.trunc(-Number(panel.getScrollX()));
    const top = Number(panel.getY()) + Number(button.getPosY()) +
        Math.trunc(-Number(panel.getScrollY()));
    return {left: left, top: top, right: left + Number(button.getWidth()),
        bottom: top + Number(button.getHeight())};
}

function inside(r, a) {
    return r.left >= a.left && r.right <= a.right &&
        r.top >= a.top && r.bottom <= a.bottom;
}

function visible(button, screen) {
    return inside(rect(button, screen.questPanel), area(screen));
}

function extent(screen) {
    const rects = global.oddBook.buttons(screen)
        .map(button => rect(button, screen.questPanel));
    if (!rects.length) throw new Error('no quest buttons');
    return {left: Math.min.apply(null, rects.map(r => r.left)),
        right: Math.max.apply(null, rects.map(r => r.right)),
        top: Math.min.apply(null, rects.map(r => r.top)),
        bottom: Math.max.apply(null, rects.map(r => r.bottom))};
}

function center(screen) {
    const panel = screen.questPanel;
    const r = extent(screen), a = area(screen);
    const dx = (r.left + r.right - a.left - a.right) / 2;
    const dy = (r.top + r.bottom - a.top - a.bottom) / 2;
    panel.setScrollX(Math.round(Number(panel.getScrollX()) + dx));
    panel.setScrollY(Math.round(Number(panel.getScrollY()) + dy));
}

function fitZoom(screen) {
    const a = area(screen), r = extent(screen);
    const ratio = Math.min((a.right - a.left) / (r.right - r.left),
        (a.bottom - a.top) / (r.bottom - r.top));
    const fit = Math.floor(Number(screen.getZoom()) * ratio / 4) * 4;
    return Math.max(4, Math.min(28, fit));
}

function zoomTo(screen, target) {
    const steps = (target - Number(screen.getZoom())) / 4;
    if (steps) screen.addZoom(steps);
    screen.questPanel.resetScroll();
    center(screen);
}

function frame(screen, normal) {
    zoomTo(screen, normal ? 16 : fitZoom(screen));
    // FTB rounds native widget dimensions to integers. Verify those actual
    // bounds and step down only in fit mode when a rounded edge clips.
    while (!inside(extent(screen), area(screen))) {
        const zoom = Number(screen.getZoom());
        if (normal || zoom <= 4) throw new Error('whole layout does not fit');
        zoomTo(screen, zoom - 4);
    }
}
global.oddQuestViewport = {frame: frame, area: area, visible: visible};
})();
