// Hosted verification only: render each restored item in the real EMI browser.
(() => {
    const Minecraft = Java.loadClass('net.minecraft.client.Minecraft');
    const Inventory = Java.loadClass('net.minecraft.client.gui.screens.inventory.InventoryScreen');
    const Emi = Java.loadClass('dev.emi.emi.api.EmiApi');
    const Search = Java.loadClass('dev.emi.emi.search.EmiSearch');
    const entries = [
        ['coke_oven_coke', 'Coke Oven Coke'],
        ['crushed_rock', 'Crushed Rock'],
        ['forged_steel_plate', 'Forged Steel Plate'],
        ['mv_grit', 'MV Mechanism Grit'],
        ['mv_compacted_core', 'Compacted MV Mechanism Core'],
        ['mv_pressed_core', 'Pressed MV Mechanism Core'],
        ['mv_blended_core', 'Blended MV Mechanism Core'],
        ['pyrolyse_oven_liner', 'Pyrolyse Oven Liner'],
    ];
    let i = 0, stage = 'join', since = 0, begun = 0, saved = false;
    const log = (msg) => console.info('ODD_QUEST_FRAMES ' + msg);
    function done(msg) { stage = 'done'; log(msg); }
    function hasId(id) {
        const it = Search.stacks.iterator();
        while (it.hasNext()) {
            const stack = it.next().getEmiStacks().iterator();
            while (stack.hasNext()) {
                if (String(stack.next().getId()) === 'odd:' + id) return true;
            }
        }
        return false;
    }
    function tick() {
        if (stage === 'done' || !Client.player) return;
        const now = Date.now();
        begun = begun || now;
        if (now - begun > 240000) return done('FAILED: timed out in ' + stage + ' at ' + i);
        const mc = Minecraft.getInstance();
        if (stage === 'join') {
            if (Emi.getIndexStacks().size() === 0 || now - begun < 25000) return;
            mc.setScreen(new Inventory(mc.player));
            stage = 'search';
        } else if (stage === 'search') {
            if (!Emi.getHandledScreen()) return;
            Emi.setSearchText('"' + entries[i][1] + '"');
            since = now;
            stage = 'settle';
        } else if (stage === 'settle') {
            if (now - since < 1500 || !hasId(entries[i][0])) return;
            const name = 'odd-frame-' + entries[i][0] + '.png';
            saved = false;
            stage = 'save';
            global.oddBook.shoot(name, () => { saved = true; log('EMI item=odd:' + entries[i][0] + ' frame=' + name); });
        } else if (stage === 'save' && saved) {
            if (++i === entries.length) return done('DONE');
            stage = 'search';
        }
    }
    ClientEvents.tick(() => {
        try { tick(); } catch (error) { done('FAILED: ' + stage + ': ' + error); }
    });
})();