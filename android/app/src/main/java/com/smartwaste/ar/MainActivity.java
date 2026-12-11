package com.smartwaste.ar;

import android.os.Bundle;
import android.os.Build;
import android.view.WindowManager;
import android.content.pm.ApplicationInfo;
import android.webkit.WebSettings;
import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {
    @Override
    public void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        // The debug app can fetch the cable-forwarded HTTP server from its HTTPS WebView.
        // Release builds retain Android's default mixed-content protection.
        if ((getApplicationInfo().flags & ApplicationInfo.FLAG_DEBUGGABLE) != 0) {
            getBridge().getWebView().getSettings().setMixedContentMode(WebSettings.MIXED_CONTENT_ALWAYS_ALLOW);
        }
        allowScreenCapture();
    }

    @Override
    public void onResume() {
        super.onResume();
        allowScreenCapture();
    }

    @Override
    public void onWindowFocusChanged(boolean hasFocus) {
        super.onWindowFocusChanged(hasFocus);
        if (hasFocus) {
            allowScreenCapture();
        }
    }

    private void allowScreenCapture() {
        // Keep screenshots available after returning from camera/file dialogs,
        // resuming the app, or recreating the activity during rotation.
        getWindow().clearFlags(WindowManager.LayoutParams.FLAG_SECURE);
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            setRecentsScreenshotEnabled(true);
        }
    }
}
