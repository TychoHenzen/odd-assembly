// Test-only helpers for quest_frames.js, which drive the FTB Quests book.

const Minecraft = Java.loadClass('net.minecraft.client.Minecraft');
const Screenshot = Java.loadClass('net.minecraft.client.Screenshot');

// Saves the frame that the game drew last to .run/client/screenshots/<name>.
function shoot(name, saved) {
    const minecraft = Minecraft.getInstance();
    const target = minecraft.getMainRenderTarget();
    Screenshot.grab(minecraft.gameDirectory, name, target, saved);
}

// Package private fields can only be read by reflection.
function field(object, name) {
    const reflected = object.getClass().getDeclaredField(name);
    reflected.setAccessible(true);
    return reflected.get(object);
}

function chapter(file, filename) {
    const all = file.getAllChapters();
    for (var i = 0; i < all.size(); i++) {
        if (String(all.get(i).getFilename()) === filename) {
            return all.get(i);
        }
    }
    return null;
}

function buttons(screen) {
    const widgets = screen.questPanel.getWidgets();
    const found = [];
    for (var i = 0; i < widgets.size(); i++) {
        var name = String(widgets.get(i).getClass().getSimpleName());
        if (name === 'QuestButton') {
            found.push(widgets.get(i));
        }
    }
    return found;
}

const quest = (button) => field(button, 'quest');

function find(screen, title) {
    return buttons(screen).filter((button) => {
        return String(quest(button).getTitle().getString()) === title;
    })[0];
}

function extent(list, unit, pixel) {
    const sorted = list.slice().sort((a, b) => unit(a) - unit(b));
    const low = sorted[0];
    const high = sorted[sorted.length - 1];
    return {units: unit(high) - unit(low), pixels: pixel(high) - pixel(low)};
}

const ratio = (span) => (span.units > 0 ? span.pixels / span.units : 0);

// Gui pixels per quest unit, and the size of the chapter in units.
function scale(list) {
    const across = extent(list, (b) => quest(b).getX(), (b) => b.getX());
    const down = extent(list, (b) => quest(b).getY(), (b) => b.getY());
    return {
        pixels: Math.max(ratio(across), ratio(down)),
        width: across.units + 1,
        height: down.units + 1,
    };
}

// The zoom steps, of 4 each, after which the whole chapter just fits.
function zoomSteps(screen) {
    const size = scale(buttons(screen));
    const panel = screen.questPanel;
    const room = Math.min(panel.width / size.width,
        panel.height / size.height);
    const zoom = screen.getZoom();
    const fit = Math.floor(zoom * room * 0.92 / size.pixels / 4) * 4;
    return (Math.max(4, Math.min(28, fit)) - zoom) / 4;
}

const selected = (screen) => {
    return String(field(screen, 'selectedChapter').getFilename());
};

global.oddBook = {chapter: chapter, find: find, zoomSteps: zoomSteps,
    selected: selected, shoot: shoot, buttons: buttons, quest: quest};
