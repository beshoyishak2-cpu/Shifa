#!/usr/bin/env python3
"""توصيل التطبيق بخدمة التتبع الأصلية في أندرويد.

بيتسمى بعد patch-launch-334-tap.py (اللي بيكتب src/lib/backgroundTrack.ts
و src/SareeTrackingBanner.tsx) وقبل بناء الويب.

اللي بيعمله:
1) src/lib/backgroundTrack.ts: بيستخدم بلجن SareeTrack الأصلي لو موجود،
   والبلجن القديم (BackgroundGeolocation) بيفضل بديل لو الأصلية مش متاحة.
   يعني نسخة الويب والبناء القديم ما بيتغيروش.
2) src/SareeTrackingBanner.tsx: بيمرر رقم الطلب للخدمة، وبيقول للمندوب
   إن التتبع بيكمل حتى لو قفل التطبيق.

مفيش أي تغيير في الشكل ولا في أي وظيفة تانية.
"""
from pathlib import Path
import sys

TRACK = Path("src/lib/backgroundTrack.ts")
BANNER = Path("src/SareeTrackingBanner.tsx")


def fail(message):
    print("ERROR: " + message)
    sys.exit(1)


def replace_once(text, old, new, label):
    if new in text:
        return text  # التعديل متطبق بالفعل
    if old not in text:
        raise SystemExit("مش لاقي مكان التعديل: " + label)
    return text.replace(old, new, 1)


# --------------------------------------------------------- backgroundTrack.ts
if not TRACK.is_file():
    fail("src/lib/backgroundTrack.ts مش موجود")

track = TRACK.read_text(encoding="utf-8")

if "SareeTrack" not in track:
    track = replace_once(
        track,
        "const BG: any = (() => { try { return registerPlugin('BackgroundGeolocation'); } catch { return null; } })();",
        """const BG: any = (() => { try { return registerPlugin('BackgroundGeolocation'); } catch { return null; } })();

// خدمة أندرويد الأصلية: هي اللي بتخلي الإرسال يكمّل بعد ما المندوب يشيل التطبيق
// من قايمة التطبيقات أو الشاشة مقفولة. لو مش موجودة (نسخة ويب أو بناء قديم)
// بنرجع للبلجن العادي زي الأول بالظبط.
const NATIVE: any = (() => {
  try {
    if (Capacitor.getPlatform() !== 'android') return null;
    if (!Capacitor.isPluginAvailable('SareeTrack')) return null;
    return registerPlugin('SareeTrack');
  } catch { return null; }
})();

export const nativeTrackAvailable = () => !!NATIVE;""",
        "تعريف خدمة SareeTrack",
    )

    track = replace_once(
        track,
        "export const backgroundTrackAvailable = () => Capacitor.isNativePlatform() && !!BG;",
        "export const backgroundTrackAvailable = () => Capacitor.isNativePlatform() && (!!NATIVE || !!BG);",
        "backgroundTrackAvailable",
    )

    track = replace_once(
        track,
        "export async function startBackgroundTrack(onPoint?: (lat: number, lng: number) => void): Promise<BgStop | null> {\n  if (!backgroundTrackAvailable()) return null;\n  await askNotificationPermission();",
        """export async function startBackgroundTrack(onPoint?: (lat: number, lng: number) => void, orderId?: string): Promise<BgStop | null> {
  if (!backgroundTrackAvailable()) return null;

  // المسار الأساسي على أندرويد: الخدمة الأصلية. بتقرا الموقع وتبعت لوحدها،
  // فمش بتتأثر بقفل الشاشة ولا بشيل التطبيق من قايمة التطبيقات.
  if (NATIVE && orderId) {
    try {
      if (!supabase) throw new Error('no supabase client');
      const { data } = await supabase.auth.getSession();
      const token = data?.session?.access_token;
      const env = (import.meta as any).env || {};
      const url = String(env.VITE_SUPABASE_URL || '');
      const key = String(env.VITE_SUPABASE_ANON_KEY || env.VITE_SUPABASE_PUBLISHABLE_KEY || '');
      if (token && url && key) {
        await askNotificationPermission();
        await NATIVE.start({
          orderId,
          url,
          anonKey: key,
          accessToken: token,
          intervalMs: BACKGROUND_MIN_GAP_MS,
          distanceM: BACKGROUND_DISTANCE_FILTER_M,
        });
        return async () => { try { await NATIVE.stop({}); } catch { /* الخدمة بتقف لوحدها كمان */ } };
      }
    } catch { /* الخدمة الأصلية ما اشتغلتش: بنكمل بالبلجن العادي */ }
  }

  await askNotificationPermission();""",
        "بداية startBackgroundTrack",
    )

TRACK.write_text(track, encoding="utf-8")

for needle in ["SareeTrack", "nativeTrackAvailable", "NATIVE.start(", "orderId", "registerPlugin('BackgroundGeolocation')"]:
    if needle not in TRACK.read_text(encoding="utf-8"):
        fail("backgroundTrack.ts ناقص: " + needle)

# ------------------------------------------------------- SareeTrackingBanner.tsx
if not BANNER.is_file():
    fail("src/SareeTrackingBanner.tsx مش موجود")

banner = BANNER.read_text(encoding="utf-8")

banner = replace_once(
    banner,
    """      const s = await startBackgroundTrack((lat, lng) => {
        if (!dest) return;
        setDistance(metresBetween({ lat, lng }, dest));
        setLastPing(Date.now());
      });""",
    """      const s = await startBackgroundTrack((lat, lng) => {
        if (!dest) return;
        setDistance(metresBetween({ lat, lng }, dest));
        setLastPing(Date.now());
      }, orderId);""",
    "تمرير رقم الطلب للخدمة",
)

banner = replace_once(
    banner,
    "حتى لو الشاشة مقفولة.'",
    "حتى لو الشاشة مقفولة أو التطبيق اتقفل.'",
    "نص إشعار المندوب",
)

BANNER.write_text(banner, encoding="utf-8")

if "}, orderId);" not in BANNER.read_text(encoding="utf-8"):
    fail("رقم الطلب مش واصل للخدمة")

print("تم: التطبيق بقى بيستخدم خدمة التتبع الأصلية، والبلجن القديم بديل لو مش موجودة")
