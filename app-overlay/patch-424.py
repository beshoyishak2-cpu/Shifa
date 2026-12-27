#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
424 — أبسط مسار ممكن لصورة الإعلان (بشوي: «كانت شغالة الأول»).

بنشيل كل حاجة زودناها: بلجن الكاميرا، تحويل canvas/createImageBitmap، فلترة النوع.
الباقي: input type=file accept="image/*" زي الأصل، الملف بيتخزن في الـstate، المعاينة
بتظهر فورًا من URL.createObjectURL، والرفع بيطلع الملف الأصلي زي ما هو (حد ٥ ميجا من
التخزين مع رسالة عربية)، وسطر تشخيص باسم الملف وحجمه ونوعه.
   Idempotent.
"""
import pathlib, sys

ROOT = pathlib.Path('.')
ADS = ROOT / 'src' / 'SareeAds.tsx'
MARK = 's3-ad-plain-424'


def rd(p):
    return p.read_text(encoding='utf-8')


def wr(p, s):
    p.write_text(s, encoding='utf-8')


def sub(s, old, new, where, count=1):
    if old not in s:
        raise SystemExit('424: anchor missing in %s: %s' % (where, old[:90]))
    return s.replace(old, new, count)


s = rd(ADS)
if MARK in s:
    print('424: already applied')
    sys.exit(0)

# ١) شيل مسار الموبايل (بلجن الكاميرا)
s = sub(s, "import { isNativeApp, pickAdPhotoDataUrl } from './lib/mobile'; /* s3-ad-native-423 */\n", "",
        'ads/dropMobileImport')

old_native = """  /* s3-ad-native-423: على الموبايل بنجيب الصورة من بلجن الكاميرا الأصلي (JPEG جاهز)، والويب بيفضل input عادي */
  const pickPhotoNative = async () => {
    if (!db || uploading) return;
    setImgErr(''); setPickInfo('');
    try {
      const dataUrl = await pickAdPhotoDataUrl();
      if (!dataUrl) { setImgErr('مفيش صورة اتاختارت.'); setUploadState('error'); return; }
      const res = await fetch(dataUrl);
      const blob = await res.blob();
      const file = new File([blob], 'ad.jpg', { type: blob.type || 'image/jpeg' });
      await pickImage(file);
    } catch (e) {
      const msg = 'تعذر فتح صور الموبايل. لو رفضت إذن الصور من إعدادات التطبيق، فعّله وجرّب تاني.';
      setImgErr(msg); setUploadState('error'); notifyE(msg);
    }
  };

"""
s = sub(s, old_native, "", 'ads/dropNativeFn')

old_cond = """          {isNativeApp() ? (
            <button type="button" className="outline" disabled={uploading || busy} onClick={() => void pickPhotoNative()} style={{ padding: '10px 16px', borderRadius: 10, fontWeight: 800 }}>
              {uploadState === 'uploading' ? 'بيترفع…' : (form.image_url || localPreview) ? 'تغيير الصورة' : 'ارفع صورة'}
            </button>
          ) : (
          <label"""
new_cond = """          <label"""
s = sub(s, old_cond, new_cond, 'ads/dropCond')

s = sub(s, """            />
          </label>
          )}""",
        """            />
          </label>""", 'ads/dropCondClose')

# ٢أ) شيل دالة التحويل لـJPEG خالص
if 'async function reencodeToJpeg' in s:
    a = s.index('async function reencodeToJpeg')
    b = s.index('async function shrinkImage')
    s = s[:a] + s[b:]

# ٢) شيل التحويل: بنرفع الملف الأصلي زي ما هو
if '/* s3-ad-pick-422: بنجرب createImageBitmap' in s:
    old_shrink = s[s.index('/* s3-ad-pick-422: بنجرب createImageBitmap'):s.index('async function shrinkImage')]
    s = s.replace(old_shrink, '', 1)
old_shrink_body = s[s.index('async function shrinkImage'):s.index('export default function SareeAds')]
new_shrink_body = """async function shrinkImage(file: File): Promise<{ blob: Blob; ext: string; type: string }> {
  /* %s: بنرفع الملف الأصلي زي ما هو — مفيش أي تحويل على الجهاز */
  const type = String(file.type || 'image/jpeg');
  const ext = type.includes('png') ? 'png' : type.includes('webp') ? 'webp' : type.includes('jpeg') || type.includes('jpg') ? 'jpg' : 'jpg';
  return { blob: file, ext, type };
}

""" % MARK
s = s.replace(old_shrink_body, new_shrink_body, 1)

# ٣) شيل رفض النوع من الأول (الحد ٥ ميجا بس هو اللي بيمنع)
old_type = """    /* s3-ad-pick-422: مش بنرفض النوع من الأول — بنحاول نحوله، ولو مش قادر نقول السبب والمعاينة بتفضل ظاهرة */
    const ft = String(file.type || '').toLowerCase();
"""
if old_type in s:
    s = s.replace(old_type, "", 1)

wr(ADS, s)
print('424: plain file input, original file uploaded as-is, instant preview + file diagnostics')
