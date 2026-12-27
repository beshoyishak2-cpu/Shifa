#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
422 — اختيار صورة الإعلان على أندرويد WebView.

المشكلة: الـinput كان مخفي بـdisplay:none وبيتفتح بكليك برمجي. على WebView أندرويد
المنتقي بيفتح لكن الملف ما بيوصلش للصفحة (مفيش onChange)، فالخانة تفضل «ارفع صورة».

١) الـinput نفسه بقى هو زر الضغط (label شفاف فوقه) — لمسة حقيقية على عنصر الملف،
   مش كليك برمجي، وده اللي بيضمن رجوع الملف من منتقي أندرويد.
٢) سطر تشخيص صغير تحت الخانة: اسم الملف وحجمه ونوعه (أو «مفيش ملف وصل»).
٣) المعاينة فورًا من URL.createObjectURL قبل أي معالجة.
٤) التحويل لـJPEG بـcreateImageBitmap أول (أخف على الذاكرة) وبعده Image، وأقصى بعد 1600.
٥) لو التحويل فشل: بنرفع الملف الأصلي لو نوعه مسموح، ولو HEIC بنقول له بالعربي
   مع بقاء المعاينة على الشاشة (مفيش خانة بتفضل فاضية).
   Idempotent.
"""
import pathlib, sys

ROOT = pathlib.Path('.')
ADS = ROOT / 'src' / 'SareeAds.tsx'
MARK = 's3-ad-pick-422'


def rd(p):
    return p.read_text(encoding='utf-8')


def wr(p, s):
    p.write_text(s, encoding='utf-8')


def sub(s, old, new, where, count=1):
    if old not in s:
        raise SystemExit('422: anchor missing in %s: %s' % (where, old[:80]))
    return s.replace(old, new, count)


s = rd(ADS)
if MARK in s:
    print('422: already applied')
    sys.exit(0)

# ١) حالة سطر التشخيص
s = sub(s, "  const [uploadState, setUploadState] = useState<'idle' | 'uploading' | 'ok' | 'error'>('idle');",
        "  const [uploadState, setUploadState] = useState<'idle' | 'uploading' | 'ok' | 'error'>('idle');\n"
        "  /* %s: سطر تشخيص بسيط — بيقول الملف وصل ولا لأ وبياناته */\n"
        "  const [pickInfo, setPickInfo] = useState('');" % MARK,
        'ads/pickInfoState')

# ٢) زر الصورة = الـinput نفسه (لمسة حقيقية) + سطر التشخيص
old_input = """          <input ref={fileRef} type="file" accept="image/*" style={{ display: 'none' }} onChange={e => void pickImage(e.target.files?.[0])} />"""
new_input = """          {/* %s: الـinput نفسه هو زر الضغط (شفاف فوق الليبل) — كليك حقيقي مش برمجي */}
          <label className="outline" style={{ position: 'relative', display: 'inline-flex', alignItems: 'center', justifyContent: 'center', overflow: 'hidden', padding: '10px 16px', borderRadius: 10, fontWeight: 800 }}>
            {uploadState === 'uploading' ? 'بيترفع…' : (form.image_url || localPreview) ? 'تغيير الصورة' : 'ارفع صورة'}
            <input
              ref={fileRef}
              type="file"
              accept="image/*"
              style={{ position: 'absolute', inset: 0, width: '100%%', height: '100%%', opacity: 0, cursor: 'pointer' }}
              onChange={e => {
                const f = e.target.files && e.target.files[0];
                setPickInfo(f ? (f.name + ' · ' + Math.round(f.size / 1024) + 'KB · ' + (f.type || 'نوع غير معروف')) : 'مفيش ملف وصل من المنتقي');
                void pickImage(f);
              }}
            />
          </label>""" % MARK
s = sub(s, old_input, new_input, 'ads/inputLabel')

old_btn = """            <button type="button" className="outline" disabled={uploading || busy} onClick={() => fileRef.current?.click()} /* s3-ad-file-421: منتقي الملفات العادي — البلجن الأصلي مش متاح في الـAPK */>
              {uploadState === 'uploading' ? 'بيترفع…' : (form.image_url || localPreview) ? 'تغيير الصورة' : 'ارفع صورة'}
            </button>"""
if old_btn in s:
    s = s.replace(old_btn, "", 1)

# ٣) سطر التشخيص تحت الخانة
s = sub(s, """          {/* s3-ad-photo-419: حالة الرفع بالعربي */}""",
        """          {/* %s: الملف وصل ولا لأ وبياناته */}
          {pickInfo && <small className="muted" role="status">الملف: {pickInfo}</small>}
          {/* s3-ad-photo-419: حالة الرفع بالعربي */}""" % MARK,
        'ads/pickInfoLine')

# ٤) pickImage: التشخيص + ما يموتش لو التحويل فشل
s = sub(s, "    setImgErr(''); setImgOk(false);\n    /* s3-ad-photo-419: المعاينة من الملف نفسه على طول — قبل أي رفع */",
        "    setImgErr(''); setImgOk(false);\n"
        "    setPickInfo(file.name + ' · ' + Math.round(file.size / 1024) + 'KB · ' + (file.type || 'نوع غير معروف'));\n"
        "    /* s3-ad-photo-419: المعاينة من الملف نفسه على طول — قبل أي رفع */",
        'ads/pickInfoInPick')

old_type_block = """    /* s3-ads-form-418: صور HEIC من الآيفون بتترفض من التخزين — بنقولها بالعربي قبل ما ترفع */
    const okTypes = ['image/jpeg', 'image/png', 'image/webp'];
    const ft = String(file.type || '').toLowerCase();
    if (ft && okTypes.indexOf(ft) < 0) {
      const msg = 'نوع الصورة مش مدعوم (' + ft + '). صوّرها كـ JPG أو PNG، أو من إعدادات الكاميرا اختار «الأكثر توافقًا»، وبعدين ارفعها تاني.';
      setImgErr(msg); notifyE(msg);
      if (fileRef.current) fileRef.current.value = '';
      return;
    }
"""
new_type_block = """    /* %s: مش بنرفض النوع من الأول — بنحاول نحوله، ولو مش قادر نقول السبب والمعاينة بتفضل ظاهرة */
    const ft = String(file.type || '').toLowerCase();
""" % MARK
s = sub(s, old_type_block, new_type_block, 'ads/typeBlock')

# ٥) shrinkImage: createImageBitmap أولاً + مهلة/حد أقصى + رفع الأصل لو التحويل فشل
old_shrink = """async function shrinkImage(file: File): Promise<{ blob: Blob; ext: string; type: string }> {"""
new_shrink = """/* %s: بنجرب createImageBitmap الأول (أخف على ذاكرة WebView) وبعده Image */
async function decodeImage(file: File): Promise<{ img: any; w: number; h: number }> {
  if (typeof createImageBitmap === 'function') {
    try {
      const bmp: any = await createImageBitmap(file);
      const w = Number(bmp.width) || 0, h = Number(bmp.height) || 0;
      if (w && h) return { img: bmp, w, h };
    } catch { /* بنكمل بالطريقة التانية */ }
  }
  const img: any = await new Promise((resolve, reject) => {
    const url = URL.createObjectURL(file);
    const el = new Image();
    el.onload = () => { URL.revokeObjectURL(url); resolve(el); };
    el.onerror = () => { URL.revokeObjectURL(url); reject(new Error('decode')); };
    el.src = url;
  });
  const w = Number(img.width || img.naturalWidth) || 0;
  const h = Number(img.height || img.naturalHeight) || 0;
  if (!w || !h) throw new Error('decode');
  return { img, w, h };
}

async function shrinkImage(file: File): Promise<{ blob: Blob; ext: string; type: string }> {""" % MARK
s = sub(s, old_shrink, new_shrink, 'ads/decodeFn')

# reencodeToJpeg يستخدم decodeImage
old_re = """async function reencodeToJpeg(file: File): Promise<Blob> {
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
  const MAX = 1800;"""
new_re = """async function reencodeToJpeg(file: File): Promise<Blob> {
  const { img: bitmap, w, h } = await decodeImage(file);
  const MAX = 1600;"""
s = sub(s, old_re, new_re, 'ads/reencodeUse')

# لو التحويل فشل: ارفع الأصل لو نوعه مسموح، وإلا رسالة واضحة (والمعاينة تفضل)
old_catch = """  let blob: Blob;
  try {
    blob = await reencodeToJpeg(file);
  } catch {
    throw new Error('مش قادر أقرا الصورة دي على التليفون. جرّب صورة تانية أو صوّرها بالكاميرا.');
  }"""
new_catch = """  let blob: Blob;
  try {
    blob = await reencodeToJpeg(file);
  } catch {
    /* %s: التحويل فشل (HEIC غالبًا) — لو النوع مسموح بنرفع الأصل بدل ما نسيب الخانة فاضية */
    const ft = String(file.type || '').toLowerCase();
    if (ft === 'image/jpeg' || ft === 'image/png' || ft === 'image/webp') {
      const ext2 = ft === 'image/png' ? 'png' : ft === 'image/webp' ? 'webp' : 'jpg';
      return { blob: file, ext: ext2, type: ft };
    }
    throw new Error('الصورة دي صيغتها ' + (ft || 'غير معروفة') + ' والتليفون مش قادر يحولها. اختار صورة JPG أو PNG.');
  }""" % MARK
s = sub(s, old_catch, new_catch, 'ads/catchFallback')

wr(ADS, s)
print('422: real tap target on the file input + pick diagnostics + memory-friendly decode + no dead-end on HEIC')
