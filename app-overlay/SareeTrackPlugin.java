package com.sari3.app;

import android.Manifest;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.os.Build;

import androidx.core.content.ContextCompat;

import com.getcapacitor.JSObject;
import com.getcapacitor.PermissionState;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;
import com.getcapacitor.annotation.Permission;
import com.getcapacitor.annotation.PermissionCallback;

/**
 * الجسر بين التطبيق (جافاسكريبت) وخدمة التتبع الأصلية.
 *
 * start: بتشغّل الخدمة للطلب النشط، وبتمرر معاها عنوان سوبابيز والمفتاح وجلسة المندوب،
 *        عشان الخدمة تقدر تبعت لوحدها والتطبيق مقفول.
 * stop:  بتوقفها أول ما الطلب يتسلّم أو يتلغي.
 * status: بترجّع هل الخدمة شغالة، لأي طلب، وكام نقطة مستنية النت.
 */
@CapacitorPlugin(
        name = "SareeTrack",
        permissions = {
                @Permission(
                        alias = "location",
                        strings = {
                                Manifest.permission.ACCESS_FINE_LOCATION,
                                Manifest.permission.ACCESS_COARSE_LOCATION
                        }
                )
        }
)
public class SareeTrackPlugin extends Plugin {

    private static final String PREFS = "saree_track";

    @PluginMethod
    public void start(PluginCall call) {
        if (getPermissionState("location") != PermissionState.GRANTED) {
            requestPermissionForAlias("location", call, "locationPermissionCallback");
            return;
        }
        startService(call);
    }

    @PermissionCallback
    private void locationPermissionCallback(PluginCall call) {
        if (getPermissionState("location") == PermissionState.GRANTED) {
            startService(call);
        } else {
            call.reject("location_permission_denied");
        }
    }

    private void startService(PluginCall call) {
        String orderId = call.getString("orderId", "");
        String url = call.getString("url", "");
        String anonKey = call.getString("anonKey", "");
        String accessToken = call.getString("accessToken", "");

        if (orderId == null || orderId.isEmpty()) {
            call.reject("order_required");
            return;
        }
        if (url == null || url.isEmpty() || anonKey == null || anonKey.isEmpty()
                || accessToken == null || accessToken.isEmpty()) {
            call.reject("credentials_required");
            return;
        }

        Long intervalMs = call.getLong("intervalMs", 20000L);
        Double distanceM = call.getDouble("distanceM", 100d);

        Context context = getContext();
        Intent intent = new Intent(context, SareeTrackService.class);
        intent.setAction(SareeTrackService.ACTION_START);
        intent.putExtra(SareeTrackService.EXTRA_ORDER_ID, orderId);
        intent.putExtra(SareeTrackService.EXTRA_URL, url);
        intent.putExtra(SareeTrackService.EXTRA_KEY, anonKey);
        intent.putExtra(SareeTrackService.EXTRA_TOKEN, accessToken);
        intent.putExtra(SareeTrackService.EXTRA_INTERVAL_MS, intervalMs == null ? 20000L : intervalMs.longValue());
        intent.putExtra(SareeTrackService.EXTRA_DISTANCE_M, distanceM == null ? 100d : distanceM);

        try {
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
                ContextCompat.startForegroundService(context, intent);
            } else {
                context.startService(intent);
            }
        } catch (Exception error) {
            call.reject("service_start_failed: " + error.getMessage());
            return;
        }

        JSObject result = new JSObject();
        result.put("started", true);
        result.put("orderId", orderId);
        call.resolve(result);
    }

    @PluginMethod
    public void stop(PluginCall call) {
        Context context = getContext();
        try {
            context.stopService(new Intent(context, SareeTrackService.class));
        } catch (Exception ignored) {
            // الخدمة مش شغالة أصلاً
        }
        SharedPreferences.Editor editor = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE).edit();
        editor.putBoolean("active", false);
        editor.apply();

        JSObject result = new JSObject();
        result.put("stopped", true);
        call.resolve(result);
    }

    @PluginMethod
    public void status(PluginCall call) {
        Context context = getContext();
        SharedPreferences prefs = context.getSharedPreferences(PREFS, Context.MODE_PRIVATE);
        JSObject result = new JSObject();
        result.put("active", prefs.getBoolean("active", false));
        result.put("orderId", prefs.getString("orderId", ""));
        result.put("queued", prefs.getString("queue", "").isEmpty() ? 0 : prefs.getString("queue", "").split(";").length);
        result.put("startedAt", prefs.getLong("startedAt", 0L));
        call.resolve(result);
    }
}
