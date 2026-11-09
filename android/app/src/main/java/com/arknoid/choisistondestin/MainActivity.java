package com.arknoid.choisistondestin;

import android.content.pm.ActivityInfo;
import android.os.Bundle;
import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {
    @Override
    public void onCreate(Bundle savedInstanceState) {
        // Téléphones : portrait uniquement. Tablettes (≥ 600 dp) : portrait au démarrage,
        // la lecture débloque la rotation (sf-orientation.js → plugin ScreenOrientation).
        setRequestedOrientation(ActivityInfo.SCREEN_ORIENTATION_PORTRAIT);
        super.onCreate(savedInstanceState);
    }
}
