package pl.pepsi.mixin;

import net.minecraft.client.gui.DrawContext;
import net.minecraft.client.gui.screen.SplashOverlay;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import pl.pepsi.PixelLogo;

@Mixin(SplashOverlay.class)
public class SplashOverlayMixin {
    @Shadow private float progress;

    @Inject(method = "render", at = @At("TAIL"))
    private void pepsi$splash(DrawContext c, int mx, int my, float delta, CallbackInfo ci) {
        int w = c.getScaledWindowWidth(), h = c.getScaledWindowHeight();
        c.fill(0, 0, w, h, 0xFF050A1E);
        PixelLogo.draw(c, w / 2, h / 2 - 25, 5);
        int x = w / 2 - 100, y = h / 2 + 30;
        c.fill(x, y, x + 200, y + 4, 0xFF1C2550);
        c.fill(x, y, x + (int) (200 * progress), y + 4, 0xFFE3173E);
    }
}
