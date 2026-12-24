// Test-only client script. scripts\test-client.ps1 -QuestFrames <folder> copies it into
// .run\client\kubejs\client_scripts for one run and removes it afterwards, so it never ships
// (scripts/ is in .packwizignore).
//
// After the world has loaded it opens the FTB Quests book on the Steam, MV and AE2 chapters
// in turn and saves one screenshot of each with Minecraft's own Screenshot.grab. It then puts
// the game's cursor over the MV Assembler quest, through GLFW on the game's own window, and
// saves a fourth frame that shows the lines the book hides until a quest is pointed at.
// Everything happens inside the game process. Nothing is sent to any other window.
//
// The frames land in .run\client\screenshots as odd-frame-*.png. The line ODD_QUEST_FRAMES
// DONE or ODD_QUEST_FRAMES FAILED in logs\kubejs\client.log tells the script that it can copy them.
//
// Rhino keeps the first value of a const that a loop declares, so loops here use var.

(function () {
    const SETTLE_MS = 2500;     // time that the book gets to lay out, because the game can draw slowly
    const WORLD_TICKS = 400;    // ticks after joining before the book opens
    const MAX_MS = 240000;      // gives up after this long in the book

    const Minecraft = Java.loadClass('net.minecraft.client.Minecraft');
    const Screenshot = Java.loadClass('net.minecraft.client.Screenshot');
    const ClientQuestFile = Java.loadClass('dev.ftb.mods.ftbquests.client.ClientQuestFile');
    const GLFW = Java.loadClass('org.lwjgl.glfw.GLFW');

    const SHOTS = [
        { name: 'odd-frame-1-steam.png', chapter: 'steam' },
        { name: 'odd-frame-2-mv.png', chapter: 'mv' },
        { name: 'odd-frame-3-ae2.png', chapter: 'ae2' },
        { name: 'odd-frame-4-mv-assembler-hover.png', chapter: 'mv', hover: 'MV Assembler' },
    ];

    let joined = 0;
    let started = 0;
    let index = 0;
    let stage = 'open';
    let since = 0;
    let finished = false;
    let hoverAt = null;         // where the cursor goes, in window pixels
    let book = null;            // the quest screen that openGui returned, which stays open for all frames

    function log(text) {
        console.info('ODD_QUEST_FRAMES ' + text);
    }

    function finish(text) {
        finished = true;
        log(text);
    }

    function waited(ms) {
        return Date.now() - since >= ms;
    }

    function goTo(next) {
        stage = next;
        since = Date.now();
    }

    function findChapter(file, filename) {
        const chapters = file.getAllChapters();
        for (var i = 0; i < chapters.size(); i++) {
            if (String(chapters.get(i).getFilename()) === filename) return chapters.get(i);
        }
        return null;
    }

    // Some of the fields that the script needs are package private, which only reflection reads.
    function field(object, name) {
        const reflected = object.getClass().getDeclaredField(name);
        reflected.setAccessible(true);
        return reflected.get(object);
    }

    function selectedFilename(screen) {
        return String(field(screen, 'selectedChapter').getFilename());
    }

    function questButtons(screen) {
        const widgets = screen.questPanel.getWidgets();
        const buttons = [];
        for (var i = 0; i < widgets.size(); i++) {
            var widget = widgets.get(i);
            if (String(widget.getClass().getSimpleName()) === 'QuestButton') buttons.push(widget);
        }
        return buttons;
    }

    function findButton(screen, title) {
        const buttons = questButtons(screen);
        for (var i = 0; i < buttons.length; i++) {
            if (String(field(buttons[i], 'quest').getTitle().getString()) === title) return buttons[i];
        }
        return null;
    }

    // Gui pixels per quest unit, read from the two quests that stand furthest apart on each axis.
    function pixelsPerUnit(buttons) {
        function span(unit, pixel) {
            var low = buttons[0], high = buttons[0];
            buttons.forEach(function (button) {
                if (unit(button) < unit(low)) low = button;
                if (unit(button) > unit(high)) high = button;
            });
            return { units: unit(high) - unit(low), pixels: pixel(high) - pixel(low) };
        }
        const horizontal = span(function (b) { return field(b, 'quest').getX(); }, function (b) { return b.getX(); });
        const vertical = span(function (b) { return field(b, 'quest').getY(); }, function (b) { return b.getY(); });
        return {
            x: horizontal.units > 0 ? horizontal.pixels / horizontal.units : 0,
            y: vertical.units > 0 ? vertical.pixels / vertical.units : 0,
            width: horizontal.units + 1,
            height: vertical.units + 1,
        };
    }

    // The zoom, in steps of 4, at which the whole chapter still fits the panel.
    function fitSteps(screen) {
        const scale = pixelsPerUnit(questButtons(screen));
        const panel = screen.questPanel;
        const zoom = screen.getZoom();
        const room = Math.min(panel.width * 0.92 / scale.width, panel.height * 0.92 / scale.height);
        const target = Math.max(4, Math.min(28, 4 * Math.floor(zoom * room / Math.max(scale.x, scale.y) / 4)));
        log('scale ' + scale.x + ',' + scale.y + ' px per unit at zoom ' + zoom + ', chapter ' + scale.width + 'x'
            + scale.height + ' units, panel ' + panel.width + 'x' + panel.height + ', target zoom ' + target
            + ', fps ' + Minecraft.getInstance().getFps());
        return (target - zoom) / 4;
    }

    // Calls MouseHandler.onMove(window, x, y), the method that GLFW's cursor callback calls. It is private,
    // and its name in the Forge jar is the SRG name m_91561_.
    function moveMouse(minecraft, x, y) {
        const Long = Java.loadClass('java.lang.Long');
        const Double = Java.loadClass('java.lang.Double');
        const mouse = minecraft.mouseHandler;
        const method = mouse.getClass().getDeclaredMethod('m_91561_', Long.TYPE, Double.TYPE, Double.TYPE);
        method.setAccessible(true);
        method.invoke(mouse, Long.valueOf(String(minecraft.getWindow().getWindow())), Double.valueOf(String(x)), Double.valueOf(String(y)));
    }

    function grab(minecraft, name) {
        Screenshot.grab(minecraft.gameDirectory, name, minecraft.getMainRenderTarget(), function (message) {
            log('saved ' + name);
        });
    }

    function step() {
        const minecraft = Minecraft.getInstance();
        const file = ClientQuestFile.INSTANCE;
        const shot = SHOTS[index];
        if (stage === 'open') {
            const chapter = findChapter(file, shot.chapter);
            if (chapter === null) return finish('FAILED no chapter ' + shot.chapter);
            if (book === null) book = ClientQuestFile.openGui();
            book.selectChapter(chapter);
            const visible = file.getVisibleChapters(file.selfTeamData);
            const names = [];
            for (var i = 0; i < visible.size(); i++) names.push(String(visible.get(i).getFilename()));
            log('opened ' + shot.chapter + ', the game shows the book: ' + (minecraft.screen === book) + ', same as the book file keeps: '
                + (file.getQuestScreen().get() === book) + ', visible chapters ' + names.join(','));
            goTo('chosen');
        } else if (stage === 'chosen') {
            if (!waited(SETTLE_MS)) return;
            const screen = book;
            if (selectedFilename(screen) !== shot.chapter) return finish('FAILED the book shows ' + selectedFilename(screen));
            const steps = fitSteps(screen);
            if (steps !== 0) screen.addZoom(steps);
            screen.questPanel.resetScroll();
            log('zoom ' + screen.getZoom());
            goTo('zoomed');
        } else if (stage === 'zoomed') {
            if (!waited(SETTLE_MS)) return;
            if (!shot.hover) return goTo('grab');
            const screen = book;
            const button = findButton(screen, shot.hover);
            if (button === null) return finish('FAILED no quest button ' + shot.hover);
            const window = minecraft.getWindow();
            // getX of a quest button is its place in the scrolled content, so the scroll comes off.
            const qp = book.questPanel;
            const ratio = window.getScreenWidth() / window.getGuiScaledWidth();
            const x = (button.getX() - qp.getScrollX() + button.getWidth() / 2) * ratio;
            const y = (button.getY() - qp.getScrollY() + button.getHeight() / 2) * ratio;
            log('cursor to ' + shot.hover + ' at ' + x + ',' + y + ' of ' + window.getScreenWidth() + 'x'
                + window.getScreenHeight());
            hoverAt = { x: x, y: y };
            log('mouse was at ' + minecraft.mouseHandler.xpos() + ',' + minecraft.mouseHandler.ypos());
            GLFW.glfwSetCursorPos(window.getWindow(), x, y);
            goTo('moved');
        } else if (stage === 'moved') {
            if (!waited(500)) return;
            const mouse = minecraft.mouseHandler;
            log('after glfwSetCursorPos the game has the mouse at ' + mouse.xpos() + ',' + mouse.ypos());
            if (Math.abs(mouse.xpos() - hoverAt.x) > 2 || Math.abs(mouse.ypos() - hoverAt.y) > 2) {
                // The window did not get a mouse event, so the game's own handler is told, in the game process.
                moveMouse(minecraft, hoverAt.x, hoverAt.y);
                log('after onMove the game has the mouse at ' + mouse.xpos() + ',' + mouse.ypos());
            }
            goTo('hover');
        } else if (stage === 'hover') {
            if (!waited(SETTLE_MS)) return;
            const button = findButton(book, shot.hover);
            log('mouse over ' + shot.hover + ': ' + button.isMouseOver());
            goTo('grab');
        } else if (stage === 'grab') {
            grab(minecraft, shot.name);
            goTo('saved');
        } else if (stage === 'saved') {
            if (!waited(1500)) return;
            index++;
            if (index >= SHOTS.length) return finish('DONE');
            goTo('open');
        }
    }

    ClientEvents.tick(function (event) {
        if (finished || !Client.player) return;
        if (++joined < WORLD_TICKS || ClientQuestFile.INSTANCE === null) return;
        if (started === 0) started = Date.now();
        if (Date.now() - started > MAX_MS) return finish('FAILED timeout in stage ' + stage + ' of ' + SHOTS[index].name);
        try {
            step();
        } catch (error) {
            console.error('ODD_QUEST_FRAMES error in stage ' + stage + ': ' + error);
            finish('FAILED ' + error);
        }
    });
})();
