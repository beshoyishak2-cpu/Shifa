#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
421 — رجوع منتقي الملفات العادي + تحويل أي صورة لـJPEG على الجهاز.

السبب: الـAPK مافيهوش إذن CAMERA في الـAndroidManifest، فنداء @capacitor/camera
على الموبايل بيفشل (أو ميعملش حاجة)، بينما الويب بيعدي عادي. الرجوع لـinput
type=file هو المسار اللي بيفتح منتقي الصور فعلاً على تليفونه.

١) الزر بيرجع يفتح input type=file مباشرة، وaccept="image/*" بدون فلترة.
٢) أي صورة بتتحول لـJPEG على الجهاز بـcanvas (أقصى بعد 1800، جودة 0.85) قبل الرفع.
٣) لو الصورة مش قابلة للفك: رسالة عربية ثابتة على الشاشة.
٤) المعاينة من الملف المحلي فورًا + سطر حالة دائم (زي 419).
   Idempotent.
"""
import pathlib, sys

ROOT = pathlib.Path('.')
ADS = ROOT / 'src' / 'SareeAds.tsx'
MARK = 's3-ad-file-421'


def rd(p):
    return p.read_text(encoding='utf-8')


def wr(p, s):
    p.write_text(s, encoding='utf-8')


def sub(s, old, new, where, count=1):
    if old not in s:
        raise SystemExit('421: anchor missing in %s: %s' % (where, old[:80]))
    return s.replace(old, new, count)


s = rd(ADS)
if MARK in s:
    print('421: already applied')
    sys.exit(0)

# ١) الزر: منتقي الملفات دايماً
s = sub(s, "onClick={() => { if (isNativeApp()) void pickImageNative(); else fileRef.current?.click(); }}",
        "onClick={() => fileRef.current?.click()} /* %s: منتقي الملفات العادي — البلجن الأصلي مش متاح في الـAPK */" % MARK,
        'ads/button')

# ٢) شيل دالة الكاميرا الأصلية واستيرادها
old_native = """  /* s3-ad-photo-419: على الموبايل بنجيب الصورة من كاميرا النظام (JPEG جاهز) بدل منتقي الملفات */
  const pickImageNative = async () => {
    if (!db || uploading) return;
    setImgErr('');
    try {
      const blob = await pickAdPhotoBlob();
      if (!blob) return;
      const file = new File([blob], 'ad.jpg', { type: blob.type || 'image/jpeg' });
      await pickImage(file);
    } catch {
      const msg = 'تعذر فتح صور الموبايل. جرّب تاني.';
      setImgErr(msg); setUploadState('error'); notifyE(msg);
    }
  };

"""
s = sub(s, old_native, "", 'ads/removeNative')
s = sub(s, "import { isNativeApp, pickAdPhotoBlob } from './lib/mobile'; /* s3-ad-photo-419 */\n", "",
        'ads/removeImport')

# ٣) accept بدون فلترة
s = sub(s, 'accept="image/jpeg,image/png,image/webp"', 'accept="image/*"', 'ads/accept')

# ٤) تحويل أي صورة لـJPEG على الجهاز
old_shrink_start = "async function shrinkImage(file: File): Promise<{ blob: Blob; ext: string; type: string }> {"
new_shrink = """/* %s: بنحوّل أي صورة لـJPEG على الجهاز بـcanvas — مهما كان نوعها الأصلي (HEIC/PNG/WebP/GIF) */
async function reencodeToJpeg(file: File): Promise<Blob> {
  const bitmap: any = await new Promise((resolve, reject) => {
    const url = URL.createObjectURL(file);
    const img = new Image();
    img.onload = () => { URL.revokeObjectURL(url); resolve(img); };
    img.onerror = () => { URL.revokeObjectURL(url); reject(new Error('decode')); };
    img.src = url;
  });
  const w = Number(bitmap.width || bitmap.naturalWidth) || 0;
  const h = Number(bitmap.height || bitmap.naturalHeight) || 0;
  if (!w || !h) throw new Error('decode');
  const MAX = 1800;
  const scale = Math.min(1, MAX / Math.max(w, h));
  const cw = Math.max(1, Math.round(w * scale));
  const ch = Math.max(1, Math.round(h * scale));
  const canvas = document.createElement('canvas');
  canvas.width = cw; canvas.height = ch;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('decode');
  ctx.fillStyle = '#fff';
  ctx.fillRect(0, 0, cw, ch);
  ctx.drawImage(bitmap as any, 0, 0, cw, ch);
  const out = await new Promise<Blob | null>(res => { try { canvas.toBlob(b => res(b), 'image/jpeg', 0.85); } catch { res(null); } });
  if (!out || !out.size) throw new Error('encode');
  return out;
}

async function shrinkImage(file: File): Promise<{ blob: Blob; ext: string; type: string }> {""" % MARK
s = sub(s, old_shrink_start, new_shrink, 'ads/shrinkFn')

old_body = """  // البنرات صور عريضة وفيها نص، فبتاخد جودة أعلى من صور المنتجات
  const blob = await sareeCompressImage(file, 'banner');
  const type = String(blob.type || 'image/jpeg');
  const ext = type.includes('webp') ? 'webp' : type.includes('png') ? 'png' : 'jpg';
  return { blob, ext, type };"""
new_body = """  /* %s: أي صورة بتتحول لـJPEG على الجهاز قبل الرفع — مش بنرفع الأصل ولا بنعتمد على نوعه */
  let blob: Blob;
  try {
    blob = await reencodeToJpeg(file);
  } catch {
    throw new Error('مش قادر أقرا الصورة دي على التليفون. جرّب صورة تانية أو صوّرها بالكاميرا.');
  }
  const type = 'image/jpeg';
  const ext = 'jpg';
  return { blob, ext, type };""" % MARK
s = sub(s, old_body, new_body, 'ads/shrinkBody')

# تحديث اختبار 418 (كان بيثبت accept المفلتر) + اختبار للباتش
tp = ROOT / 'tests' / 'build418.test.cjs'
t = tp.read_text(encoding='utf-8')
t = t.replace("""  assert.ok(ads.includes('accept="image/jpeg,image/png,image/webp"'),'الأنواع المدعومة بس');""",
              """  assert.ok(ads.includes('accept="image/*"'),'منتقي الصور العادي بدون فلترة');""")
tp.write_text(t, encoding='utf-8')

(ROOT / 'tests' / 'build421.test.cjs').write_text("""const test=require('node:test');const assert=require('node:assert/strict');const fs=require('node:fs');const path=require('node:path');
const read=(p)=>fs.readFileSync(path.join(__dirname,'..',p),'utf8');
test('421 صورة الإعلان: منتقي عادي، تحويل لـJPEG على الجهاز، وإيرور ثابت',()=>{
  const ads=read('src/SareeAds.tsx');
  assert.ok(ads.includes('accept="image/*"'),'منتقي الملفات بدون فلترة');
  assert.ok(!ads.includes('pickAdPhotoBlob'),'مفيش اعتماد على بلجن الكاميرا الأصلي');
  assert.ok(ads.includes('async function reencodeToJpeg'),'في تحويل لـJPEG على الجهاز');
  assert.ok(ads.includes("canvas.toBlob(b => res(b), 'image/jpeg'"),'التحويل بيطلع JPEG');
  assert.ok(ads.includes('URL.createObjectURL(file)'),'معاينة من الملف المحلي');
  assert.ok(ads.includes("uploadState === 'error'"),'سطر إيرور ثابت على الشاشة');
});
""", encoding='utf-8')

# استيراد الضغط القديم مابقاش مستخدم بعد ما بقينا نعيد الترميز بأنفسنا
if "sareeCompressImage" not in s.replace("import { sareeCompressImage } from './lib/img';", ""):
    s = s.replace("import { sareeCompressImage } from './lib/img';\n", "", 1)

wr(ADS, s)
print('421: plain file input + always JPEG via canvas + persistent error line')
