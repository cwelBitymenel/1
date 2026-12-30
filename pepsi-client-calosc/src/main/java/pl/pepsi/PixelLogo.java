package pl.pepsi;

import net.minecraft.client.gui.DrawContext;

/** Napis PEPSI z klocków - działa nawet zanim załadują się czcionki. */
public class PixelLogo {
    private static final String[] ROWS = {
        "XXX XXX XXX XXX XXX",
        "X X X   X X X    X ",
        "XXX XX  XXX XXX  X ",
        "X   X   X     X  X ",
        "X   XXX X   XXX XXX"
    };

    public static void draw(DrawContext c, int centerX, int y, int s) {
        int x = centerX - ROWS[0].length() * s / 2;
        for (int r = 0; r < ROWS.length; r++)
            for (int i = 0; i < ROWS[r].length(); i++)
                if (ROWS[r].charAt(i) == 'X')
                    c.fill(x + i * s, y + r * s, x + (i + 1) * s, y + (r + 1) * s, 0xFFFFFFFF);
    }
}
