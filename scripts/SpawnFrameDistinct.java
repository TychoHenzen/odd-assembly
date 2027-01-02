import java.awt.image.BufferedImage;
import java.io.IOException;
import java.nio.file.Path;
import javax.imageio.ImageIO;
import java.util.Arrays;

// Compare world structure, not PNG hashes, HUD overlays or global illumination.
class SpawnFrameDistinct {
    private static final String[] DIRECTIONS = {"north", "south", "east", "west"};
    private static final int GRID = 10;
    private static final int X = 160, Y = 135, WIDTH = 560, HEIGHT = 495;
    private static final double MIN_DISTANCE = 0.18;
    private static final double MIN_TILE_CHANGE = 0.35;
    private static final int MIN_CHANGED_BINS = 20;

    private static BufferedImage read(Path path) throws IOException {
        var image = ImageIO.read(path.toFile());
        if (image == null || image.getWidth() != 1600 || image.getHeight() != 900) {
            throw new IOException("Unexpected frame format: " + path);
        }
        return image;
    }

    private static int luminance(int rgb) {
        return (77 * ((rgb >> 16) & 255) + 150 * ((rgb >> 8) & 255) + 29 * (rgb & 255) + 128) >> 8;
    }

    // Dense local edge averages tolerate tiny render jitter. The left world-only
    // rectangle avoids the actual warning/tutorial toasts, held item, chat, HUD and crosshair.
    private static double[] tile(BufferedImage image, int col, int row) {
        int left = X + WIDTH * col / GRID, right = X + WIDTH * (col + 1) / GRID;
        int top = Y + HEIGHT * row / GRID, bottom = Y + HEIGHT * (row + 1) / GRID;
        double horizontal = 0, vertical = 0;
        for (int y = top; y < bottom; y++) {
            for (int x = left; x < right; x++) {
                int value = luminance(image.getRGB(x, y));
                horizontal += Math.abs(value - luminance(image.getRGB(x + 4, y)));
                vertical += Math.abs(value - luminance(image.getRGB(x, y + 4)));
            }
        }
        int area = (right - left) * (bottom - top);
        return new double[]{horizontal / area, vertical / area};
    }

    static double[] signature(BufferedImage image) {
        double[] bins = new double[2 * GRID * GRID];
        int index = 0;
        for (int row = 0; row < GRID; row++) {
            for (int col = 0; col < GRID; col++) {
                var pair = tile(image, col, row);
                bins[index++] = pair[0];
                bins[index++] = pair[1];
            }
        }
        double mean = Math.max(1, Arrays.stream(bins).average().orElseThrow());
        for (int i = 0; i < bins.length; i++) bins[i] /= mean;
        return bins;
    }

    static boolean different(double[] a, double[] b) {
        double total = 0;
        int changed = 0;
        for (int i = 0; i < a.length; i++) {
            double delta = Math.abs(a[i] - b[i]);
            total += delta;
            if (delta > MIN_TILE_CHANGE) changed++;
        }
        double distance = total / a.length;
        System.out.printf("structure=%.3f changed=%d/%d%n", distance, changed, a.length);
        return distance >= MIN_DISTANCE && changed >= MIN_CHANGED_BINS;
    }

    private static boolean compare(double[][] images) {
        boolean distinct = true;
        for (int i = 0; i < images.length; i++) {
            for (int j = i + 1; j < images.length; j++) {
                System.out.printf("FRAME SCENE %s/%s ", DIRECTIONS[i], DIRECTIONS[j]);
                distinct &= different(images[i], images[j]);
            }
        }
        return distinct;
    }

    public static void main(String[] args) throws IOException {
        double[][] images = new double[DIRECTIONS.length][];
        for (int i = 0; i < DIRECTIONS.length; i++) {
            String name = "odd-spawn-" + DIRECTIONS[i] + ".png";
            images[i] = signature(read(Path.of(args[0], name)));
        }
        if (!compare(images)) throw new IOException("Two screenshots share the same scene");
    }
}
