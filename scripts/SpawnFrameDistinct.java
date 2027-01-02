import java.awt.image.BufferedImage;
import java.io.IOException;
import java.nio.file.Path;
import javax.imageio.ImageIO;

// Compare the actual PNG scene, not its byte hash or HUD/chat overlays.
class SpawnFrameDistinct {
    private static final String[] DIRECTIONS = {
        "north", "south", "east", "west"
    };
    private static final int GRID = 20;
    private static final int MIN_COLOR_CHANGE = 20;
    private static final double MIN_CHANGED_FRACTION = 0.15;
    private static final int SAMPLE_COLUMNS = 15;
    private static final int SAMPLE_ROWS = 15;

    private static BufferedImage read(Path path) throws IOException {
        var image = ImageIO.read(path.toFile());
        if (image == null || image.getWidth() != 1600 ||
                image.getHeight() != 900) {
            throw new IOException("Unexpected frame format: " + path);
        }
        return image;
    }

    private static int[] samples(Path path) throws IOException {
        var image = read(path);
        // Avoid corner notifications, chat, hotbar and central crosshair.
        int[] values = new int[SAMPLE_COLUMNS * SAMPLE_ROWS - 1];
        int index = 0;
        for (int y = 3; y < 18; y++) {
            for (int x = 3; x < 18; x++) {
                if (x != 10 || y != 10) {
                    values[index++] = image.getRGB(image.getWidth() * x / GRID,
                            image.getHeight() * y / GRID);
                }
            }
        }
        return values;
    }

    private static boolean changed(int a, int b) {
        for (int shift = 0; shift < 24; shift += 8) {
            int difference = ((a >> shift) & 255) - ((b >> shift) & 255);
            if (Math.abs(difference) > MIN_COLOR_CHANGE) {
                return true;
            }
        }
        return false;
    }

    private static double difference(int[] a, int[] b) {
        int count = 0;
        for (int index = 0; index < a.length; index++) {
            if (changed(a[index], b[index])) {
                count++;
            }
        }
        return (double) count / a.length;
    }

    private static boolean compare(int[][] images) {
        boolean distinct = true;
        for (int i = 0; i < images.length; i++) {
            for (int j = i + 1; j < images.length; j++) {
                double fraction = difference(images[i], images[j]);
                System.out.printf("FRAME SCENE %s/%s changed=%.1f%%%n",
                        DIRECTIONS[i], DIRECTIONS[j], fraction * 100);
                distinct &= fraction >= MIN_CHANGED_FRACTION;
            }
        }
        return distinct;
    }

    public static void main(String[] args) throws IOException {
        int[][] images = new int[DIRECTIONS.length][];
        for (int i = 0; i < DIRECTIONS.length; i++) {
            String name = "odd-spawn-" + DIRECTIONS[i] + ".png";
            images[i] = samples(Path.of(args[0], name));
        }
        if (!compare(images)) {
            throw new IOException("Two screenshots share the same scene");
        }
    }
}
