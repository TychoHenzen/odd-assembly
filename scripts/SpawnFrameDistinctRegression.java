import java.awt.Color;
import java.awt.Graphics2D;
import java.awt.image.BufferedImage;
import java.nio.file.Path;
import javax.imageio.ImageIO;

// Standalone regression: javac SpawnFrameDistinct*.java; java SpawnFrameDistinctRegression [archived-frames]
class SpawnFrameDistinctRegression {
    private static BufferedImage scene(int spacing) {
        var image = new BufferedImage(1600, 900, BufferedImage.TYPE_INT_RGB);
        var painter = image.createGraphics();
        painter.setColor(new Color(36, 36, 36));
        painter.fillRect(0, 0, 1600, 900);
        painter.setColor(new Color(48, 48, 48));
        for (int x = 0; x < 1600; x += spacing) {
            for (int y = 0; y < 900; y += spacing) {
                painter.fillRect(x, y, spacing - 4, spacing - 4);
            }
        }
        painter.dispose();
        return image;
    }

    private static BufferedImage alter(BufferedImage source, int mode) {
        var image = new BufferedImage(1600, 900, BufferedImage.TYPE_INT_RGB);
        Graphics2D painter = image.createGraphics();
        int offset = mode == 2 ? 2 : 0;
        painter.drawImage(source, offset, offset, null);
        if (mode == 0) {
            painter.setColor(Color.RED);
            painter.fillRect(914, 90, 686, 440); // large warning/tutorial overlays
            painter.fillRect(0, 720, 900, 180);  // hotbar/chat
            painter.fillRect(780, 430, 40, 40);  // crosshair
        }
        if (mode == 1) {
            painter.setColor(new Color(0, 0, 0, 51));
            painter.fillRect(0, 0, 1600, 900); // global brightness reduction
        }
        painter.dispose();
        return image;
    }

    private static void negative(BufferedImage image, BufferedImage candidate, String label) {
        if (SpawnFrameDistinct.different(SpawnFrameDistinct.signature(image),
                SpawnFrameDistinct.signature(candidate))) {
            throw new AssertionError("Duplicate scene was accepted: " + label);
        }
    }

    private static void check(BufferedImage image) {
        negative(image, image, "identical");
        negative(image, alter(image, 0), "HUD-only");
        negative(image, alter(image, 1), "illumination-only");
        negative(image, alter(image, 2), "two-pixel shift");
    }

    private static void archived(Path root) throws Exception {
        SpawnFrameDistinct.main(new String[]{root.toString()});
        for (String direction : new String[]{"north", "south", "east", "west"}) {
            check(ImageIO.read(root.resolve("odd-spawn-" + direction + ".png").toFile()));
        }
    }

    public static void main(String[] args) throws Exception {
        var near = scene(22);
        var far = scene(40);
        var painter = near.createGraphics();
        painter.setColor(new Color(28, 48, 36));
        painter.fillRect(160, 135, 250, 495);
        painter.dispose();
        if (!SpawnFrameDistinct.different(SpawnFrameDistinct.signature(near),
                SpawnFrameDistinct.signature(far))) {
            throw new AssertionError("Distinct dark wall structure was rejected");
        }
        check(near);
        check(far);
        for (String arg : args) archived(Path.of(arg));
        System.out.println("PASS distinct real scenes and duplicate/HUD/lighting/jitter negatives");
    }
}
