const test = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');
const root = path.join(__dirname, '..');
const read = (f) => fs.readFileSync(path.join(root, f), 'utf8');
const exists = (f) => fs.existsSync(path.join(root, f));

// 710: التتبع يكمّل والتطبيق مقفول — خدمة أندرويد في المقدمة، على سوبابيز، بنفس الخريطة.

test('710 the app uses the native tracking service when it exists', () => {
  const bg = read('src/lib/backgroundTrack.ts');
  assert.ok(bg.includes("registerPlugin('SareeTrack')"), 'native plugin loaded through registerPlugin');
  assert.ok(bg.includes('Capacitor.isPluginAvailable'), 'only used when the device actually has it');
  assert.ok(bg.includes('NATIVE.start('), 'the service is started for the active order');
  assert.ok(bg.includes('accessToken: token'), 'the courier session is handed to the service');
  assert.ok(bg.includes('intervalMs: BACKGROUND_MIN_GAP_MS'), '20 second cap');
  assert.ok(bg.includes('distanceM: BACKGROUND_DISTANCE_FILTER_M'), '100 metre filter');
  assert.ok(bg.includes('NATIVE.stop('), 'stopping the service when the order ends');
});

test('710 the old plugin stays as the fallback so nothing that works today breaks', () => {
  const bg = read('src/lib/backgroundTrack.ts');
  assert.ok(bg.includes("registerPlugin('BackgroundGeolocation')"), 'old plugin still there');
  assert.ok(bg.includes('distanceFilter: BACKGROUND_DISTANCE_FILTER_M'), 'old watcher untouched');
  assert.ok(bg.includes('export const backgroundTrackAvailable'), 'same public helper');
  const banner = read('src/SareeTrackingBanner.tsx');
  assert.ok(banner.includes('startBackgroundTrack'), 'the driver card still starts tracking');
  assert.ok(banner.includes('}, orderId);'), 'the order id reaches the service');
  assert.ok(banner.includes('وصلت؟'), 'the arrived button is untouched');
});

test('710 the android service is a real foreground service that survives the app being swiped away', () => {
  const service = read('app-overlay/SareeTrackService.java');
  assert.ok(service.includes('extends Service'), 'it is an android Service');
  assert.ok(service.includes('startForeground('), 'runs in the foreground');
  assert.ok(service.includes('FOREGROUND_SERVICE_TYPE_LOCATION'), 'foreground type location');
  assert.ok(service.includes('onTaskRemoved'), 'handles the app being swiped from recents');
  assert.ok(service.includes('keeping the tracking service alive'), 'does not stop on task removal');
  assert.ok(service.includes('START_STICKY'), 'the system restarts it if it is killed');
  assert.ok(service.includes('FusedLocationProviderClient'), 'fused location provider');
  assert.ok(service.includes('PRIORITY_HIGH_ACCURACY'), 'accurate enough for delivery');
  assert.ok(service.includes('MAX_RUNTIME_MS'), 'a hard 4 hour cap so it can never run forever');
  // The shipped 364 manifest carries fine/coarse location, FOREGROUND_SERVICE,
  // FOREGROUND_SERVICE_LOCATION, POST_NOTIFICATIONS and the SareeTrackService declaration, and it
  // deliberately does not ask for ACCESS_BACKGROUND_LOCATION: tracking runs in a foreground service,
  // so there is no background-location prep script to run.
  const perms = read('app-overlay/patch-android-location-permissions.py');
  const fgs = read('app-overlay/patch-android-fgs-track.py');
  assert.ok(!perms.includes('ACCESS_BACKGROUND_LOCATION') && !fgs.includes('ACCESS_BACKGROUND_LOCATION'),
    'the app never asks for background location');
  assert.ok(fgs.includes('android:foregroundServiceType="location"'), 'the service declares the location type');
});

test('710 the service posts to supabase only while an order is active and stops by itself', () => {
  const service = read('app-overlay/SareeTrackService.java');
  assert.ok(service.includes('/rest/v1/rpc/set_courier_live_location'), 'same rpc as today');
  assert.ok(!/firebase|realtimedatabase/i.test(service), 'no firebase realtime database');
  assert.ok(!/google\.android\.gms\.maps|maps\.google/i.test(service), 'no google maps');
  assert.ok(service.includes('EXTRA_ORDER_ID'), 'the active order is required to run');
  assert.ok(service.includes('missing order or credentials, not starting'), 'refuses to run without an order');
  assert.ok(service.includes('ACTION_STOP'), 'the app can stop it');
  assert.ok(service.includes('تم التسليم') && service.includes('ملغي'), 'stops on delivered or cancelled');
  assert.ok(service.includes('maybeCheckOrder'), 'checks the order on the server too, so a swipe-away cannot leave it running');
});

test('710 a lost connection keeps the last points and sends them when it is back', () => {
  const service = read('app-overlay/SareeTrackService.java');
  assert.ok(service.includes('NetworkCallback'), 'listens for the network coming back');
  assert.ok(service.includes('onAvailable'), 'flushes the queue when it returns');
  assert.ok(service.includes('core.markSent()'), 'a point leaves the queue only after a successful send');
  assert.ok(service.includes('keeping the queue'), 'a failed send keeps the point');
  assert.ok(service.includes('P_QUEUE'), 'the queue survives the service being restarted');

  const core = read('app-overlay/SareeTrackCore.java');
  assert.ok(core.includes('public String serialize()'), 'queue can be saved');
  assert.ok(core.includes('public void restore(String raw)'), 'queue can be restored');
  assert.ok(core.includes('Math.abs(lat) > 90d'), 'bad coordinates are rejected');
});

test('710 the send rate stays every 100 metres at most once per 20 seconds', () => {
  const core = read('app-overlay/SareeTrackCore.java');
  assert.ok(core.includes('distanceMetres'), 'distance filter');
  assert.ok(core.includes('minGapMs'), 'time cap');
  assert.ok(core.includes('now - lastSentAt >= minGapMs'), 'never faster than the cap');
  assert.ok(core.includes('>= distanceMetres'), 'a real move inside the gap is kept for later');
  const bg = read('src/lib/backgroundTrack.ts');
  assert.ok(bg.includes('BACKGROUND_DISTANCE_FILTER_M = 100'), '100 metres');
  assert.ok(bg.includes('BACKGROUND_MIN_GAP_MS = 20000'), '20 seconds');
});

test('710 the tracking logic is tested on the build machine, not only by eye', () => {
  assert.ok(exists('app-overlay/SareeTrackCoreTest.java'), 'a runnable test for the logic');
  const harness = read('app-overlay/SareeTrackCoreTest.java');
  assert.ok(harness.includes('firstPointSendsImmediately'), 'first point sends');
  assert.ok(harness.includes('twentySecondHeartbeatSendsWhenNotMoving'), 'the 20 second cap');
  assert.ok(harness.includes('offlineQueueKeepsOrderAndCap'), 'offline queue order and cap');
  assert.ok(harness.includes('serializeRestoreRoundTrip'), 'queue survives a restart');
  const workflow = read('.github/workflows/mobile-build-4b2042f3.yml');
  assert.ok(workflow.includes('app-overlay/SareeTrackCoreTest.java'), 'the build compiles and runs it');
  assert.ok(workflow.includes('com.sari3.app.SareeTrackCoreTest'), 'and fails the build if it breaks');
});

test('710 the android prep declares the service correctly and the build checks the apk', () => {
  const py = read('app-overlay/patch-android-fgs-track.py');
  assert.ok(py.includes('android:stopWithTask="false"'), 'the service is not stopped with the task');
  assert.ok(py.includes('android:foregroundServiceType="location"'), 'foreground service type location');
  assert.ok(py.includes('SareeTrackPlugin.class'), 'the plugin is registered in MainActivity');
  assert.ok(py.includes('play-services-location'), 'the location library is added');
  assert.ok(py.includes('FOREGROUND_SERVICE_LOCATION'), 'android 14 permission');

  const workflow = read('.github/workflows/mobile-build-4b2042f3.yml');
  assert.ok(workflow.includes('patch-fgs-track.py'), 'the source patch runs');
  assert.ok(workflow.includes('patch-android-fgs-track.py'), 'the android patch runs');
  assert.ok(workflow.includes('SareeTrackService'), 'the built app is checked for the service');
});

test('710 nothing else in the app changes shape', () => {
  const patch = read('app-overlay/patch-fgs-track.py');
  assert.ok(!/style\.css/.test(patch), 'no style changes');
  assert.ok(!/App\.tsx/.test(patch), 'no screen changes');
  assert.ok(!/firebase/i.test(patch), 'no firebase');
  assert.ok(!/maps\.googleapis|google\.maps/i.test(patch), 'no google maps');
});
