package pl.pepsi;

import net.minecraft.client.MinecraftClient;
import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.narration.NarrationMessageBuilder;
import net.minecraft.client.gui.widget.PressableWidget;
import net.minecraft.text.Text;

public class PepsiButton extends PressableWidget {
    private final Runnable action;
    private final int color;

    public PepsiButton(int x, int y, int w, int h, String label, int color, Runnable action) {
        super(x, y, w, h, Text.literal(label));
        this.color = color;
        this.action = action;
    }

    @Override public void onPress() { action.run(); }

    @Override
    protected void renderWidget(DrawContext c, int mx, int my, float delta) {
        c.fill(getX(), getY(), getX() + width, getY() + height, isSelected() ? 0xFF3A66FF : color);
        c.drawCenteredTextWithShadow(MinecraftClient.getInstance().textRenderer, getMessage(),
                getX() + width / 2, getY() + (height - 8) / 2, 0xFFFFFFFF);
    }

    @Override
    protected void appendClickableNarrations(NarrationMessageBuilder b) { appendDefaultNarrations(b); }
}
