package com.sari3.app;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.app.Service;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.pm.PackageManager;
import android.content.pm.ServiceInfo;
import android.location.Location;
import android.net.ConnectivityManager;
import android.net.Network;
import android.net.NetworkCapabilities;
import android.net.NetworkRequest;
import android.os.Build;
import android.os.Handler;
import android.os.IBinder;
import android.os.Looper;
import android.util.Log;

import androidx.annotation.NonNull;
import androidx.annotation.Nullable;
import androidx.core.app.NotificationCompat;
import androidx.core.content.ContextCompat;

import com.google.android.gms.location.FusedLocationProviderClient;
import com.google.android.gms.location.LocationCallback;
import com.google.android.gms.location.LocationRequest;
import com.google.android.gms.location.LocationResult;
import com.google.android.gms.location.LocationServices;
import com.google.android.gms.location.Priority;

import java.io.BufferedReader;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/**
 * خدمة الموقع في المقدمة (Foreground Service).
 *
 * ليه موجودة؟ تتبع المندوب كان بيقف أول ما التطبيق يتشال من قايمة التطبيقات،
 * لأن الإرسال كان من الجافاسكريبت جوه الـWebView. الخدمة دي بتقرا الموقع وتبعت
 * على سوبابيز من جوّه أندرويد، فبتكمل والتطبيق مقفول أو الشاشة مقفولة.
 *
 * قواعد الأمان:
 *  - مبتشتغلش غير لما التطبيق يطلبها لطلب نشط (وبترجّع معاها رقم الطلب).
 *  - بتقف لوحدها أول ما الطلب يتسلّم أو يتلغي (من التطبيق أو من السيرفر).
 *  - سقف ٤ ساعات تشغيل متواصل، حتى لو حد نسي.
 *  - مفيش ACCESS_BACKGROUND_LOCATION، ومفيش تتبع من غير طلب.
 */
public class SareeTrackService extends Service {

    private static final String TAG = "SareeTrack";

    public static final String ACTION_START = "com.sari3.app.SAREE_TRACK_START";
    public static final String ACTION_STOP = "com.sari3.app.SAREE_TRACK_STOP";

    public static final String EXTRA_ORDER_ID = "orderId";
    public static final String EXTRA_URL = "url";
    public static final String EXTRA_KEY = "anonKey";
    public static final String EXTRA_TOKEN = "accessToken";
    public static final String EXTRA_INTERVAL_MS = "intervalMs";
    public static final String EXTRA_DISTANCE_M = "distanceM";

    private static final String PREFS = "saree_track";
    private static final String P_ACTIVE = "active";
    private static final String P_ORDER = "orderId";
    private static final String P_URL = "url";
    private static final String P_KEY = "key";
    private static final String P_TOKEN = "token";
    private static final String P_QUEUE = "queue";
    private static final String P_STARTED = "startedAt";
    private static final String P_INTERVAL = "intervalMs";
    private static final String P_DISTANCE = "distanceM";

    private static final String CHANNEL_ID = "saree_track_service";
    private static final int NOTIFICATION_ID = 7101;
    private static final long MAX_RUNTIME_MS = 4L * 60L * 60L * 1000L;
    private static final long TICK_MS = 20000L;
    private static final long ORDER_CHECK_MS = 120000L;
    private static final int MAX_QUEUE = 120;

    private final Object lock = new Object();
    private final ExecutorService io = Executors.newSingleThreadExecutor();
    private final Handler handler = new Handler(Looper.getMainLooper());

    private FusedLocationProviderClient fused;
    private LocationCallback callback;
    private SareeTrackCore core;
    private ConnectivityManager.NetworkCallback networkCallback;
    private volatile boolean flushing = false;
    private volatile boolean running = false;
    private long lastOrderCheckAt = 0L;

    private final Runnable tick = new Runnable() {
        @Override
        public void run() {
            if (!running) return;
            long startedAt = prefs().getLong(P_STARTED, System.currentTimeMillis());
            if (System.currentTimeMillis() - startedAt > MAX_RUNTIME_MS) {
                Log.w(TAG, "runtime cap reached on tick");
                stopEverything();
                return;
            }
            if (queued() > 0) flush();
            maybeCheckOrder();
            handler.postDelayed(this, TICK_MS);
        }
    };

    @Override
    public void onCreate() {
        super.onCreate();
        fused = LocationServices.getFusedLocationProviderClient(this);
        createChannel();
    }

    @Override
    public int onStartCommand(@Nullable Intent intent, int flags, int startId) {
        String action = intent == null ? null : intent.getAction();

        if (ACTION_STOP.equals(action)) {
            Log.i(TAG, "stop requested");
            stopEverything();
            return START_NOT_STICKY;
        }

        boolean hasOrder = false;
        if (intent != null && ACTION_START.equals(action)) {
            String previousOrder = prefs().getString(P_ORDER, "");
            String newOrder = safe(intent.getStringExtra(EXTRA_ORDER_ID));
            save(intent);
            hasOrder = true;
            if (running && previousOrder != null && !previousOrder.equals(newOrder)) {
                Log.i(TAG, "order changed from " + previousOrder + " to " + newOrder);
                stopTracking();
            }
        } else {
            hasOrder = prefs().getBoolean(P_ACTIVE, false);
        }

        if (!hasOrder) {
            // الخدمة اتنادت من غير طلب نشط (زي إعادة تشغيل النظام): مفيش حاجة نعملها
            stopEverything();
            return START_NOT_STICKY;
        }

        startTracking();
        return START_STICKY;
    }

    @Override
    public void onTaskRemoved(Intent rootIntent) {
        // المندوب شال التطبيق من قايمة التطبيقات: الخدمة بتكمل زي ما هي.
        Log.i(TAG, "task removed, keeping the tracking service alive");
        super.onTaskRemoved(rootIntent);
    }

    @Override
    public void onDestroy() {
        stopTracking();
        super.onDestroy();
    }

    @Nullable
    @Override
    public IBinder onBind(Intent intent) {
        return null;
    }

    // ------------------------------------------------------------------ start

    private void save(Intent intent) {
        SharedPreferences.Editor editor = prefs().edit();
        editor.putBoolean(P_ACTIVE, true);
        editor.putString(P_ORDER, safe(intent.getStringExtra(EXTRA_ORDER_ID)));
        editor.putString(P_URL, safe(intent.getStringExtra(EXTRA_URL)));
        editor.putString(P_KEY, safe(intent.getStringExtra(EXTRA_KEY)));
        editor.putString(P_TOKEN, safe(intent.getStringExtra(EXTRA_TOKEN)));
        editor.putLong(P_INTERVAL, intent.getLongExtra(EXTRA_INTERVAL_MS, 20000L));
        editor.putFloat(P_DISTANCE, (float) intent.getDoubleExtra(EXTRA_DISTANCE_M, 100d));
        editor.putLong(P_STARTED, System.currentTimeMillis());
        editor.apply();
    }

    private void startTracking() {
        // لازم startForeground يتنادى بسرعة بعد startForegroundService،
        // وإلا أندرويد بيرمي استثناء ويقفل التطبيق.
        if (!startForegroundCompat()) {
            Log.w(TAG, "could not start in the foreground, stopping");
            stopEverything();
            return;
        }

        if (running) {
            // الخدمة شغالة: التوكن الجديد اتحفظ فوق، والإرسال بيقراه من التخزين كل مرة
            Log.i(TAG, "already running, credentials refreshed");
            flush();
            return;
        }

        SharedPreferences p = prefs();
        String orderId = safe(p.getString(P_ORDER, ""));
        String url = safe(p.getString(P_URL, ""));
        String key = safe(p.getString(P_KEY, ""));
        String token = safe(p.getString(P_TOKEN, ""));
        long startedAt = p.getLong(P_STARTED, System.currentTimeMillis());

        if (orderId.isEmpty() || url.isEmpty() || key.isEmpty() || token.isEmpty()) {
            Log.w(TAG, "missing order or credentials, not starting");
            stopEverything();
            return;
        }
        if (System.currentTimeMillis() - startedAt > MAX_RUNTIME_MS) {
            Log.w(TAG, "runtime cap reached, stopping");
            stopEverything();
            return;
        }
        if (!hasLocationPermission()) {
            Log.w(TAG, "no location permission, not starting");
            stopEverything();
            return;
        }

        long interval = Math.max(5000L, p.getLong(P_INTERVAL, 20000L));
        double distance = p.getFloat(P_DISTANCE, 100f);
        synchronized (lock) {
            core = new SareeTrackCore(distance, interval, MAX_QUEUE);
            core.restore(p.getString(P_QUEUE, ""));
        }

        LocationRequest request = new LocationRequest.Builder(Priority.PRIORITY_HIGH_ACCURACY, interval)
                .setMinUpdateIntervalMillis(interval)
                .setMinUpdateDistanceMeters(0f)
                .setWaitForAccurateLocation(false)
                .build();

        callback = new LocationCallback() {
            @Override
            public void onLocationResult(@NonNull LocationResult result) {
                Location location = result.getLastLocation();
                if (location == null) return;
                Double accuracy = location.hasAccuracy() ? (double) location.getAccuracy() : null;
                boolean sendNow;
                synchronized (lock) {
                    if (core == null) return;
                    sendNow = core.onLocation(location.getLatitude(), location.getLongitude(),
                            accuracy, System.currentTimeMillis());
                }
                saveQueue();
                if (sendNow) flush();
            }
        };

        try {
            fused.requestLocationUpdates(request, callback, Looper.getMainLooper());
        } catch (SecurityException error) {
            Log.w(TAG, "location updates refused: " + error.getMessage());
            stopEverything();
            return;
        }

        watchNetwork();
        running = true;
        handler.removeCallbacks(tick);
        handler.postDelayed(tick, TICK_MS);
        Log.i(TAG, "tracking started for order " + orderId + " every " + interval + "ms / " + distance + "m");
    }

    // ------------------------------------------------------------------- stop

    private void stopEverything() {
        prefs().edit().putBoolean(P_ACTIVE, false).apply();
        stopTracking();
        stopSelf();
    }

    private void stopTracking() {
        running = false;
        handler.removeCallbacks(tick);
        if (callback != null && fused != null) {
            try {
                fused.removeLocationUpdates(callback);
            } catch (Exception ignored) {
                // الخدمة بتتقفل، مفيش داعي نزعج المستخدم
            }
        }
        callback = null;
        if (networkCallback != null) {
            try {
                ConnectivityManager manager = (ConnectivityManager) getSystemService(Context.CONNECTIVITY_SERVICE);
                if (manager != null) manager.unregisterNetworkCallback(networkCallback);
            } catch (Exception ignored) {
                // مش مسجل أصلاً
            }
            networkCallback = null;
        }
        try {
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.N) {
                stopForeground(STOP_FOREGROUND_REMOVE);
            } else {
                stopForeground(true);
            }
        } catch (Exception ignored) {
            // مفيش إشعار شغال
        }
    }

    // ------------------------------------------------------------------ queue

    private int queued() {
        synchronized (lock) {
            return core == null ? 0 : core.queueSize();
        }
    }

    private void saveQueue() {
        String raw;
        synchronized (lock) {
            if (core == null) return;
            raw = core.serialize();
        }
        prefs().edit().putString(P_QUEUE, raw).apply();
    }

    private void flush() {
        if (flushing) return;
        if (queued() == 0) return;
        if (!isOnline()) return;
        flushing = true;
        io.execute(new Runnable() {
            @Override
            public void run() {
                try {
                    while (true) {
                        SareeTrackCore.Point point;
                        synchronized (lock) {
                            if (core == null) return;
                            point = core.head();
                        }
                        if (point == null) return;
                        int code = post(point);
                        if (code >= 200 && code < 300) {
                            synchronized (lock) {
                                if (core != null) core.markSent();
                            }
                            saveQueue();
                            continue;
                        }
                        // ٤٠١/٤٠٣ معناها الجلسة انتهت: بنسيب النقط في الطابور لحد ما
                        // التطبيق يتفتح بجلسة جديدة ويشغل الخدمة تاني. أي فشل تاني
                        // (نت قطع مثلاً) بيتجرّب تاني مع أول تحديث موقع أو رجوع النت.
                        Log.w(TAG, "send failed with code " + code + ", keeping the queue");
                        return;
                    }
                } finally {
                    flushing = false;
                }
            }
        });
    }

    private int post(SareeTrackCore.Point point) {
        HttpURLConnection connection = null;
        try {
            String base = safe(prefs().getString(P_URL, ""));
            String key = safe(prefs().getString(P_KEY, ""));
            String token = safe(prefs().getString(P_TOKEN, ""));
            String endpoint = trimEnd(base) + "/rest/v1/rpc/set_courier_live_location";
            byte[] body = SareeTrackCore.bodyFor(point).getBytes(StandardCharsets.UTF_8);

            connection = (HttpURLConnection) new URL(endpoint).openConnection();
            connection.setRequestMethod("POST");
            connection.setConnectTimeout(15000);
            connection.setReadTimeout(15000);
            connection.setDoOutput(true);
            connection.setRequestProperty("Content-Type", "application/json; charset=utf-8");
            connection.setRequestProperty("apikey", key);
            connection.setRequestProperty("Authorization", "Bearer " + token);
            connection.setRequestProperty("Prefer", "return=minimal");
            try (OutputStream out = connection.getOutputStream()) {
                out.write(body);
            }
            int code = connection.getResponseCode();
            drain(code >= 400 ? connection.getErrorStream() : connection.getInputStream());
            return code;
        } catch (Exception error) {
            Log.w(TAG, "send error: " + error.getMessage());
            return -1;
        } finally {
            if (connection != null) connection.disconnect();
        }
    }

    private void drain(InputStream stream) {
        if (stream == null) return;
        try (BufferedReader reader = new BufferedReader(new InputStreamReader(stream, StandardCharsets.UTF_8))) {
            while (reader.readLine() != null) {
                // بنقرا الرد عشان الاتصال يتقفل صح
            }
        } catch (Exception ignored) {
            // الرد مش مهم، كود الحالة هو اللي يهم
        }
    }

    // --------------------------------------------------------------- network

    private boolean isOnline() {
        try {
            ConnectivityManager manager = (ConnectivityManager) getSystemService(Context.CONNECTIVITY_SERVICE);
            if (manager == null) return true;
            Network active = manager.getActiveNetwork();
            if (active == null) return false;
            NetworkCapabilities capabilities = manager.getNetworkCapabilities(active);
            return capabilities != null && capabilities.hasCapability(NetworkCapabilities.NET_CAPABILITY_INTERNET);
        } catch (Exception ignored) {
            return true;
        }
    }

    private void watchNetwork() {
        if (networkCallback != null) return;
        try {
            ConnectivityManager manager = (ConnectivityManager) getSystemService(Context.CONNECTIVITY_SERVICE);
            if (manager == null) return;
            networkCallback = new ConnectivityManager.NetworkCallback() {
                @Override
                public void onAvailable(@NonNull Network network) {
                    // النت رجع: بنبعت اللي اتخزن
                    flush();
                }
            };
            NetworkRequest request = new NetworkRequest.Builder()
                    .addCapability(NetworkCapabilities.NET_CAPABILITY_INTERNET)
                    .build();
            manager.registerNetworkCallback(request, networkCallback);
        } catch (Exception ignored) {
            // لو مش قدرنا نراقب النت، الـtick كل ٢٠ ثانية هيحاول لوحده
        }
    }

    // ---------------------------------------------------------- order status

    /** لو الطلب اتسلّم أو اتلغى من السيرفر والتطبيق مقفول، الخدمة تقف لوحدها. */
    private void maybeCheckOrder() {
        long now = System.currentTimeMillis();
        if (now - lastOrderCheckAt < ORDER_CHECK_MS) return;
        lastOrderCheckAt = now;
        io.execute(new Runnable() {
            @Override
            public void run() {
                final String status = readOrderStatus();
                if ("تم التسليم".equals(status) || "ملغي".equals(status)) {
                    Log.i(TAG, "order is " + status + ", stopping");
                    handler.post(new Runnable() {
                        @Override
                        public void run() {
                            stopEverything();
                        }
                    });
                }
            }
        });
    }

    @Nullable
    private String readOrderStatus() {
        HttpURLConnection connection = null;
        try {
            String base = safe(prefs().getString(P_URL, ""));
            String key = safe(prefs().getString(P_KEY, ""));
            String token = safe(prefs().getString(P_TOKEN, ""));
            String orderId = safe(prefs().getString(P_ORDER, ""));
            if (orderId.isEmpty()) return null;
            String endpoint = trimEnd(base) + "/rest/v1/orders?select=status&id=eq." + orderId;
            connection = (HttpURLConnection) new URL(endpoint).openConnection();
            connection.setRequestMethod("GET");
            connection.setConnectTimeout(15000);
            connection.setReadTimeout(15000);
            connection.setRequestProperty("apikey", key);
            connection.setRequestProperty("Authorization", "Bearer " + token);
            int code = connection.getResponseCode();
            if (code < 200 || code >= 300) return null;
            StringBuilder body = new StringBuilder();
            try (BufferedReader reader = new BufferedReader(
                    new InputStreamReader(connection.getInputStream(), StandardCharsets.UTF_8))) {
                String line;
                while ((line = reader.readLine()) != null) body.append(line);
            }
            String text = body.toString();
            if (text.contains("تم التسليم")) return "تم التسليم";
            if (text.contains("ملغي")) return "ملغي";
            return "";
        } catch (Exception error) {
            return null;
        } finally {
            if (connection != null) connection.disconnect();
        }
    }

    // ---------------------------------------------------------- notification

    private void createChannel() {
        if (Build.VERSION.SDK_INT < Build.VERSION_CODES.O) return;
        NotificationManager manager = (NotificationManager) getSystemService(Context.NOTIFICATION_SERVICE);
        if (manager == null) return;
        NotificationChannel channel = new NotificationChannel(
                CHANNEL_ID, "تتبع موقع المندوب", NotificationManager.IMPORTANCE_LOW);
        channel.setDescription("إشعار ثابت بيوضح إن سريع بيبعت موقع المندوب لحد ما الطلب يتسلّم");
        channel.setShowBadge(false);
        channel.setSound(null, null);
        manager.createNotificationChannel(channel);
    }

    private Notification buildNotification() {
        Intent open = new Intent(this, MainActivity.class);
        open.setFlags(Intent.FLAG_ACTIVITY_NEW_TASK | Intent.FLAG_ACTIVITY_CLEAR_TOP);
        int flags = PendingIntent.FLAG_UPDATE_CURRENT;
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) flags |= PendingIntent.FLAG_IMMUTABLE;
        PendingIntent contentIntent = PendingIntent.getActivity(this, 0, open, flags);

        return new NotificationCompat.Builder(this, CHANNEL_ID)
                .setSmallIcon(R.drawable.ic_saree_track)
                .setContentTitle("سريع")
                .setContentText("بيبعت موقعك للعميل لحد ما تسلّم الطلب")
                .setOngoing(true)
                .setOnlyAlertOnce(true)
                .setShowWhen(false)
                .setPriority(NotificationCompat.PRIORITY_LOW)
                .setCategory(NotificationCompat.CATEGORY_SERVICE)
                .setContentIntent(contentIntent)
                .build();
    }

    /** بيرجّع false لو أندرويد رفض تشغيل الخدمة في المقدمة (إذن اتشال أو قيد نظام). */
    private boolean startForegroundCompat() {
        try {
            Notification notification = buildNotification();
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.Q) {
                startForeground(NOTIFICATION_ID, notification, ServiceInfo.FOREGROUND_SERVICE_TYPE_LOCATION);
            } else {
                startForeground(NOTIFICATION_ID, notification);
            }
            return true;
        } catch (Exception error) {
            Log.w(TAG, "startForeground failed: " + error.getMessage());
            return false;
        }
    }

    // ----------------------------------------------------------------- utils

    private boolean hasLocationPermission() {
        return ContextCompat.checkSelfPermission(this, android.Manifest.permission.ACCESS_FINE_LOCATION)
                == PackageManager.PERMISSION_GRANTED
                || ContextCompat.checkSelfPermission(this, android.Manifest.permission.ACCESS_COARSE_LOCATION)
                == PackageManager.PERMISSION_GRANTED;
    }

    private SharedPreferences prefs() {
        return getSharedPreferences(PREFS, Context.MODE_PRIVATE);
    }

    private static String safe(String value) {
        return value == null ? "" : value;
    }

    private static String trimEnd(String value) {
        if (value == null) return "";
        String result = value;
        while (result.endsWith("/")) result = result.substring(0, result.length() - 1);
        return result;
    }
}
