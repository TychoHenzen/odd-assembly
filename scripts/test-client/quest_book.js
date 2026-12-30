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

const selected = (screen) => {
    return String(field(screen, 'selectedChapter').getFilename());
};

global.oddBook = {chapter: chapter, find: find, field: field,
    selected: selected, shoot: shoot, buttons: buttons, quest: quest};
