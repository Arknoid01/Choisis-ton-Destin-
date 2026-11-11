package com.arknoid.choisistondestin;

import android.content.pm.ActivityInfo;
import android.graphics.Bitmap;
import android.graphics.Canvas;
import android.graphics.Color;
import android.os.Bundle;
import android.view.MotionEvent;
import android.webkit.WebView;
import androidx.core.graphics.Insets;
import androidx.core.view.ViewCompat;
import androidx.core.view.WindowCompat;
import androidx.core.view.WindowInsetsCompat;
import com.getcapacitor.BridgeActivity;
import com.getcapacitor.WebViewListener;

public class MainActivity extends BridgeActivity {
    // Hauteurs des barres système (status + boutons de navigation), en px CSS.
    // L'app est bord à bord (targetSdk 36) et env(safe-area-inset-*) vaut 0 dans le WebView :
    // on les mesure ici et on les pose en variables CSS --sf-inset-top/bottom/left/right sur <html>,
    // à chaque changement d'encart et à chaque page chargée (l'app est multi-pages).
    private float insetTop, insetBottom, insetLeft, insetRight;

    @Override
    public void onCreate(Bundle savedInstanceState) {
        // Téléphones : portrait uniquement. Tablettes (≥ 600 dp) : portrait au démarrage,
        // la lecture débloque la rotation (sf-orientation.js → plugin ScreenOrientation).
        setRequestedOrientation(ActivityInfo.SCREEN_ORIENTATION_PORTRAIT);
        super.onCreate(savedInstanceState);

        final WebView wv = getBridge().getWebView();
        ViewCompat.setOnApplyWindowInsetsListener(wv, (v, insets) -> {
            Insets b = insets.getInsets(WindowInsetsCompat.Type.systemBars() | WindowInsetsCompat.Type.displayCutout());
            float d = getResources().getDisplayMetrics().density;
            insetTop = b.top / d; insetBottom = b.bottom / d; insetLeft = b.left / d; insetRight = b.right / d;
            injectInsets(wv);
            return insets;
        });
        getBridge().addWebViewListener(new WebViewListener() {
            @Override
            public void onPageLoaded(WebView webView) {
                injectInsets(webView);
                scheduleStatusBarIcons(webView);
            }
        });
        ViewCompat.requestApplyInsets(wv);
    }

    private void injectInsets(WebView wv) {
        String js = "(function(){var s=document.documentElement.style;"
            + "s.setProperty('--sf-inset-top','" + insetTop + "px');"
            + "s.setProperty('--sf-inset-bottom','" + insetBottom + "px');"
            + "s.setProperty('--sf-inset-left','" + insetLeft + "px');"
            + "s.setProperty('--sf-inset-right','" + insetRight + "px');"
            + "s.setProperty('--android-safe-area-inset-top','" + insetTop + "px');})();";
        wv.post(() -> wv.evaluateJavascript(js, null));
    }

    // Couleur des icônes de la barre d'état : on mesure les pixels réellement affichés sous la barre
    // (bande du haut du WebView, réduite au 1/4). Fond clair → icônes sombres, sinon blanches.
    // Relancé quelques fois après chaque page (fresques, fondus d'ouverture).
    private void updateStatusBarIcons(WebView wv) {
        int w = wv.getWidth();
        int h = Math.round(insetTop * getResources().getDisplayMetrics().density);
        if (w <= 0 || h <= 0) return;
        int bw = Math.max(1, w / 4), bh = Math.max(1, h / 4);
        Bitmap bm = Bitmap.createBitmap(bw, bh, Bitmap.Config.ARGB_8888);
        Canvas c = new Canvas(bm);
        c.scale(0.25f, 0.25f);
        c.translate(-wv.getScrollX(), -wv.getScrollY());
        try { wv.draw(c); } catch (Exception e) { bm.recycle(); return; }
        int[] px = new int[bw * bh];
        bm.getPixels(px, 0, bw, 0, 0, bw, bh);
        bm.recycle();
        double sum = 0;
        for (int p : px) sum += 0.299 * Color.red(p) + 0.587 * Color.green(p) + 0.114 * Color.blue(p);
        boolean darkIcons = sum / px.length > 165;
        WindowCompat.getInsetsController(getWindow(), getWindow().getDecorView())
            .setAppearanceLightStatusBars(darkIcons);
    }

    private void scheduleStatusBarIcons(WebView wv) {
        for (int d : new int[] {400, 1200, 2600}) wv.postDelayed(() -> updateStatusBarIcons(wv), d);
    }

    // Les fonds changent surtout après un geste (fenêtre qui se ferme, page qui défile) : on remesure
    // juste après chaque toucher relâché.
    @Override
    public boolean dispatchTouchEvent(MotionEvent ev) {
        if (ev.getActionMasked() == MotionEvent.ACTION_UP && getBridge() != null) {
            WebView wv = getBridge().getWebView();
            wv.removeCallbacks(touchCheck);
            wv.postDelayed(touchCheck, 450);
            wv.postDelayed(touchCheck, 1300);
        }
        return super.dispatchTouchEvent(ev);
    }

    private final Runnable touchCheck = () -> { if (getBridge() != null) updateStatusBarIcons(getBridge().getWebView()); };

    @Override
    public void onResume() {
        super.onResume();
        if (getBridge() != null) scheduleStatusBarIcons(getBridge().getWebView());
    }
}
