// Test-only client script, copied beside quest_frames.js for one run of
// scripts/test-client.ps1 -QuestFrames <folder>. The frames to take, in order:
// the file name, the chapter, and a quest to point the mouse at (which shows
// the lines that the book hides). The three shop pages of Steam, LV and MV are
// there so that a person can judge by eye whether a heading reads as goods.
global.oddShots = [
    {name: 'odd-frame-1-steam.png', chapter: 'steam'},
    {name: 'odd-frame-2-mv.png', chapter: 'mv'},
    {name: 'odd-frame-3-ae2.png', chapter: 'ae2'},
    {name: 'odd-frame-4-mv-assembler-hover.png', chapter: 'mv',
        hover: 'MV Assembler'},
    {name: 'odd-frame-5-hv.png', chapter: 'hv'},
    {name: 'odd-frame-6-shop-hv.png', chapter: 'shop_hv'},
    {name: 'odd-frame-7-shop-steam.png', chapter: 'shop_steam'},
    {name: 'odd-frame-8-shop-lv.png', chapter: 'shop_lv'},
    {name: 'odd-frame-9-shop-mv.png', chapter: 'shop_mv'},
    {name: 'odd-frame-10-ev.png', chapter: 'ev'},
];
