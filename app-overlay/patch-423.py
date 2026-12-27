#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
423 — صورة الإعلان على الموبايل عن طريق بلجن الكاميرا الأصلي.

منتقي الملفات (input type=file) في WebView على أندرويد بيرجع بدون ملف لو الـActivity
اتعاد بناؤه، فالخانة بتفضل فاضية. الحل: على الموبايل نستخدم @capacitor/camera اللي
بيرجع JPEG جاهز مهما كان نوع الأصل، ومعاه أذونات المانيفست (patch-android-camera-permissions.py).
الويب بيفضل input عادي. كل خطوة ملفوفة بـtry/catch وبتطلع نص أحمر ثابت.
   Idempotent.
"""
import pathlib, sys

ROOT = pathlib.Path('.')
ADS = ROOT / 'src' / 'SareeAds.tsx'
MOB = ROOT / 'src' / 'lib' / 'mobile.ts'
MARK = 's3-ad-native-423'


def rd(p):
    return p.read_text(encoding='utf-8')


def wr(p, s):
    p.write_text(s, encoding='utf-8')


def sub(s, old, new, where, count=1):
    if old not in s:
        raise SystemExit('423: anchor missing in %s: %s' % (where, old[:80]))
    return s.replace(old, new, count)


if MARK in rd(ADS):
    print('423: already applied')
    sys.exit(0)

# ---------- lib/mobile.ts: صورة الإعلان من المعرض أو الكاميرا ----------
m = rd(MOB)
m = sub(m, "export async function getCurrentCoordinates() {",
        "/* %s: صورة الإعلان من الموبايل — المعرض الأول وبعده الكاميرا، والنتيجة JPEG مهما كان نوع الأصل */\n"
        "export async function pickAdPhotoDataUrl(): Promise<string | null> {\n"
        "  if (!isNativeApp()) return null;\n"
        "  const opts: any = { quality: 85, allowEditing: false, resultType: CameraResultType.DataUrl, width: 1600, height: 1600 };\n"
        "  const tries = [CameraSource.Photos, CameraSource.Camera, CameraSource.Prompt];\n"
        "  let lastErr: any = null;\n"
        "  for (const src of tries) {\n"
        "    try {\n"
        "      const photo = await Camera.getPhoto({ ...opts, source: src });\n"
        "      if (photo && photo.dataUrl) return photo.dataUrl;\n"
        "    } catch (e) { lastErr = e; }\n"
        "  }\n"
        "  if (lastErr) throw lastErr;\n"
        "  return null;\n"
        "}\n\n"
        "export async function getCurrentCoordinates() {" % MARK,
        'mobile/pickAdPhotoDataUrl')
wr(MOB, m)

# ---------- SareeAds.tsx ----------
s = rd(ADS)
s = sub(s, "import { isNativeApp, pickAdPhotoBlob } from './lib/mobile'; /* s3-ad-photo-419 */",
        "import { isNativeApp } from './lib/mobile';\n"
        "import { pickAdPhotoDataUrl } from './lib/mobile'; /* %s */" % MARK,
        'ads/import') if "import { isNativeApp, pickAdPhotoBlob } from './lib/mobile'; /* s3-ad-photo-419 */" in s else s
if 'pickAdPhotoDataUrl' not in s:
    s = sub(s, "import { arErr } from './lib/arErrors';",
            "import { arErr } from './lib/arErrors';\n"
            "import { isNativeApp, pickAdPhotoDataUrl } from './lib/mobile'; /* %s */" % MARK,
            'ads/import2')

# دالة الاختيار على الموبايل
s = sub(s, "  const resetForm = () => {",
        "  /* %s: على الموبايل بنجيب الصورة من بلجن الكاميرا الأصلي (JPEG جاهز)، والويب بيفضل input عادي */\n"
        "  const pickPhotoNative = async () => {\n"
        "    if (!db || uploading) return;\n"
        "    setImgErr(''); setPickInfo('');\n"
        "    try {\n"
        "      const dataUrl = await pickAdPhotoDataUrl();\n"
        "      if (!dataUrl) { setImgErr('مفيش صورة اتاختارت.'); setUploadState('error'); return; }\n"
        "      const res = await fetch(dataUrl);\n"
        "      const blob = await res.blob();\n"
        "      const file = new File([blob], 'ad.jpg', { type: blob.type || 'image/jpeg' });\n"
        "      await pickImage(file);\n"
        "    } catch (e) {\n"
        "      const msg = 'تعذر فتح صور الموبايل. لو رفضت إذن الصور من إعدادات التطبيق، فعّله وجرّب تاني.';\n"
        "      setImgErr(msg); setUploadState('error'); notifyE(msg);\n"
        "    }\n"
        "  };\n\n"
        "  const resetForm = () => {" % MARK,
        'ads/pickPhotoNative')

# الليبل الشفاف: على الموبايل زرار عادي بيفتح البلجن
old_label_open = """          <label className="outline" style={{ position: 'relative', display: 'inline-flex', alignItems: 'center', justifyContent: 'center', overflow: 'hidden', padding: '10px 16px', borderRadius: 10, fontWeight: 800 }}>"""
new_label_open = """          {isNativeApp() ? (
            <button type="button" className="outline" disabled={uploading || busy} onClick={() => void pickPhotoNative()} style={{ padding: '10px 16px', borderRadius: 10, fontWeight: 800 }}>
              {uploadState === 'uploading' ? 'بيترفع…' : (form.image_url || localPreview) ? 'تغيير الصورة' : 'ارفع صورة'}
            </button>
          ) : (
          <label className="outline" style={{ position: 'relative', display: 'inline-flex', alignItems: 'center', justifyContent: 'center', overflow: 'hidden', padding: '10px 16px', borderRadius: 10, fontWeight: 800 }}>"""
s = sub(s, old_label_open, new_label_open, 'ads/labelOpen')

s = sub(s, """            />
          </label>""",
        """            />
          </label>
          )}""", 'ads/labelClose')

wr(ADS, s)
print('423: native camera plugin as the phone path (gallery first), web keeps the file input')
