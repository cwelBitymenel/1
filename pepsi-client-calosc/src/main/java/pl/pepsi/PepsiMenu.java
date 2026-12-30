package pl.pepsi;

import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.Screen;
import net.minecraft.client.gui.screen.multiplayer.MultiplayerScreen;
import net.minecraft.client.gui.screen.option.OptionsScreen;
import net.minecraft.client.gui.screen.world.SelectWorldScreen;
import net.minecraft.text.Text;

public class PepsiMenu extends Screen {
    public PepsiMenu() { super(Text.literal("PEPSI CLIENT")); }

    @Override
    protected void init() {
        int x = width - 170, y = height - 120;
        addDrawableChild(new PepsiButton(x, y, 74, 20, "Singleplayer", 0xCC151C40,
                () -> client.setScreen(new SelectWorldScreen(this))));
        addDrawableChild(new PepsiButton(x + 76, y, 74, 20, "Multiplayer", 0xCC151C40,
                () -> client.setScreen(new MultiplayerScreen(this))));
        addDrawableChild(new PepsiButton(x, y + 24, 150, 32, "▶ GRAJ", 0xFFE3173E,
                () -> client.setScreen(new MultiplayerScreen(this))));
        addDrawableChild(new PepsiButton(x, y + 60, 74, 20, "Opcje", 0xCC151C40,
                () -> client.setScreen(new OptionsScreen(this, client.options))));
        addDrawableChild(new PepsiButton(x + 76, y + 60, 74, 20, "Wyjdź", 0xCC151C40,
                () -> client.scheduleStop()));
    }

    @Override
    public void renderBackground(DrawContext c, int mx, int my, float delta) {
        c.fillGradient(0, 0, width, height, 0xFF0A1A66, 0xFF02040F);
        c.fill(0, 0, width, 34, 0x66000000);
        c.fill(0, 34, width, 36, 0xFFE3173E);
        PixelLogo.draw(c, width / 2, height / 3, 6);
        c.drawCenteredTextWithShadow(textRenderer, "C L I E N T", width / 2, height / 3 + 40, 0xFFFFFFFF);
        c.drawTextWithShadow(textRenderer, "PEPSI CLIENT 1.21.4", 10, 13, 0xFFFFFFFF);
        c.drawTextWithShadow(textRenderer, client.getSession().getUsername(), 10, height - 18, 0xFFAAB4E0);
    }

    @Override public boolean shouldCloseOnEsc() { return false; }
}
