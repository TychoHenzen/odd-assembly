// Test-only helper for quest_frames.js, which moves the game's mouse.

const Game = Java.loadClass('net.minecraft.client.Minecraft');
const Long = Java.loadClass('java.lang.Long');
const Double = Java.loadClass('java.lang.Double');

// MouseHandler.onMove is what GLFW's cursor callback calls. It is private, and
// the Forge jar names it m_91561_. This moves the game's mouse, nothing else.
function move(minecraft, x, y) {
    const mouse = minecraft.mouseHandler;
    const types = [Long.TYPE, Double.TYPE, Double.TYPE];
    const method = mouse.getClass().getDeclaredMethod('m_91561_', types);
    method.setAccessible(true);
    const window = String(minecraft.getWindow().getWindow());
    method.invoke(mouse, [Long.valueOf(window), Double.valueOf(String(x)),
        Double.valueOf(String(y))]);
}

// getX of a quest button is its place in the scrolled content.
function centre(button, panel) {
    return {
        x: button.getX() - panel.getScrollX() + button.getWidth() / 2,
        y: button.getY() - panel.getScrollY() + button.getHeight() / 2,
    };
}

function pointAt(screen, button) {
    const minecraft = Game.getInstance();
    const window = minecraft.getWindow();
    const factor = window.getScreenWidth() / window.getGuiScaledWidth();
    const at = centre(button, screen.questPanel);
    move(minecraft, at.x * factor, at.y * factor);
}

function park() {
    // At the outer window edge, not over the centered quest panel.
    move(Game.getInstance(), 1, 1);
}

global.oddMouse = {pointAt: pointAt, park: park};
