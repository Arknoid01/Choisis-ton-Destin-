package com.arknoid.choisistondestin;

import android.content.pm.ActivityInfo;
import android.os.Bundle;
import android.webkit.WebView;
import androidx.core.graphics.Insets;
import androidx.core.view.ViewCompat;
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
            public void onPageLoaded(WebView webView) { injectInsets(webView); }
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
}
