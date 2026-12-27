#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
419 — صورة الإعلان: معاينة فورية + حالة واضحة + إعادة ترميز JPEG + بديل للموبايل.

١) أول ما يختار صورة: معاينتها تظهر فورًا في الخانة (من الملف نفسه، مش بعد الرفع).
٢) تحتها سطر حالة بالعربي: «بتترفع…» ثم «اترفعت ✓» أو سبب الفشل.
٣) الصورة بتتعاد ترميزها JPEG/WebP على الجهاز (canvas) قبل الرفع — من غير اعتماد على accept.
٤) على الموبايل الاختيار بيمشي على كاميرا النظام (@capacitor/camera) اللي بترجّع JPEG
   مهما كان نوع الأصل (HEIC كمان)؛ على الويب input عادي.
٥) الرفع ليه مهلة ٤٥ ثانية: لو معلّق بيقول فشل بسبب واضح بدل ما يفضل ساكت.
٦) مسودة الفورم (الخانات + رابط الصورة) بتتحفظ، فمفيش حاجة بتضيع لو الشاشة اتعادت.
   Idempotent.
"""
import pathlib, sys

ROOT = pathlib.Path('.')
SRC = ROOT / 'src'
ADS = SRC / 'SareeAds.tsx'
MOB = SRC / 'lib' / 'mobile.ts'
MARK = 's3-ad-photo-419'


def rd(p):
    return p.read_text(encoding='utf-8')


def wr(p, s):
    p.write_text(s, encoding='utf-8')


def sub(s, old, new, where, count=1):
    if old not in s:
        raise SystemExit('419: anchor missing in %s: %s' % (where, old[:70]))
    return s.replace(old, new, count)


if MARK in rd(ADS):
    print('419: already applied')
    sys.exit(0)

# ---------- lib/mobile.ts ----------
m = rd(MOB)
m = sub(m, "export async function getCurrentCoordinates() {",
        "/* %s: صورة الإعلان من كاميرا النظام — بترجّع JPEG مهما كان نوع الأصل (HEIC/HEIF كمان) */\n"
        "export async function pickAdPhotoBlob(): Promise<Blob | null> {\n"
        "  if (!isNativeApp()) return null;\n"
        "  const photo = await Camera.getPhoto({ quality: 85, allowEditing: false, resultType: CameraResultType.DataUrl, source: CameraSource.Prompt, width: 2000, height: 2000 });\n"
        "  const url = photo.dataUrl;\n"
        "  if (!url) return null;\n"
        "  const res = await fetch(url);\n"
        "  return await res.blob();\n"
        "}\n\n"
        "export async function getCurrentCoordinates() {" % MARK, 'mobile/pickAdPhotoBlob')
wr(MOB, m)

# ---------- SareeAds.tsx ----------
s = rd(ADS)

s = sub(s, "import { sareeCompressImage } from './lib/img';",
        "import { sareeCompressImage } from './lib/img';\n"
        "import { isNativeApp, pickAdPhotoBlob } from './lib/mobile'; /* %s */" % MARK,
        'SareeAds/import')

s = sub(s, "const MAX_IMAGE_MB = 5;",
        "const MAX_IMAGE_MB = 5;\n"
        "/* %s: مسودة الفورم بتتحفظ هنا لحد ما الحفظ ينجح */\n"
        "const DRAFT_KEY = 'saree3:ad-draft';\n"
        "const UPLOAD_TIMEOUT_MS = 45000;" % MARK,
        'SareeAds/consts')

# حالة اختيار/رفع الصورة
s = sub(s, "  const [imgErr, setImgErr] = useState('');",
        "  const [imgErr, setImgErr] = useState('');\n"
        "  /* %s: معاينة محلية + حالة الرفع — العميل لازم يشوف إن الصورة اتاختارت واترفعت */\n"
        "  const [localPreview, setLocalPreview] = useState('');\n"
        "  const [uploadState, setUploadState] = useState<'idle' | 'uploading' | 'ok' | 'error'>('idle');" % MARK,
        'SareeAds/state')

# pickImage: معاينة فورية + حالة + مهلة
s = sub(s, "  const pickImage = async (file?: File | null) => {\n    if (!file || !db) return;\n    setImgErr(''); setImgOk(false);",
        "  const pickImage = async (file?: File | null) => {\n"
        "    if (!file || !db) return;\n"
        "    setImgErr(''); setImgOk(false);\n"
        "    /* %s: المعاينة من الملف نفسه على طول — قبل أي رفع */\n"
        "    try { const u = URL.createObjectURL(file); setLocalPreview(u); } catch { /* */ }\n"
        "    setUploadState('uploading');" % MARK,
        'SareeAds/pickStart')

s = sub(s, "    setUploading(true);\n    try {\n      const { blob, ext, type } = await shrinkImage(file);",
        "    setUploading(true);\n    try {\n      const { blob, ext, type } = await shrinkImage(file);",
        'SareeAds/keep') if False else s

s = sub(s, "      const { error } = await db.storage.from('product-images').upload(path, blob, { contentType: type, upsert: false, cacheControl: '3600' });\n      if (error) throw new Error(arErr(error, 'ads-upload'));",
        "      /* %s: مهلة ٤٥ ثانية — مفيش سكوت لو الرفع معلّق */\n"
        "      const uploadPromise = db.storage.from('product-images').upload(path, blob, { contentType: type, upsert: false, cacheControl: '3600' });\n"
        "      const timeout = new Promise<{ error: any }>(res => setTimeout(() => res({ error: new Error('timeout') }), UPLOAD_TIMEOUT_MS));\n"
        "      const { error } = await Promise.race([uploadPromise, timeout]);\n"
        "      if (error) throw new Error(arErr(error, 'ads-upload'));" % MARK,
        'SareeAds/timeout')

s = sub(s, "      set('image_url', url);\n      setImgOk(true);\n      notify('الصورة اتغيرت — دوس حفظ');",
        "      set('image_url', url);\n      setImgOk(true);\n      setUploadState('ok');\n      notify('الصورة اترفعت ✓');",
        'SareeAds/okState')

s = sub(s, "    } catch (e) {\n      const msg = uploadErrorAr(e instanceof Error ? e.message : '');\n      setImgErr(msg);\n      notifyE('تعذر رفع الصورة: ' + msg);",
        "    } catch (e) {\n      const msg = uploadErrorAr(e instanceof Error ? e.message : '');\n      setImgErr(msg);\n      setUploadState('error');\n      notifyE('تعذر رفع الصورة: ' + msg);",
        'SareeAds/errState')

# زر الصورة: على الموبايل كاميرا النظام
s = sub(s, "onClick={() => fileRef.current?.click()}",
        "onClick={() => { if (isNativeApp()) void pickImageNative(); else fileRef.current?.click(); }}",
        'SareeAds/button')

s = sub(s, "  const resetForm = () => { setForm(EMPTY); setImgErr(''); setImgOk(false); };",
        "  /* %s: على الموبايل بنجيب الصورة من كاميرا النظام (JPEG جاهز) بدل منتقي الملفات */\n"
        "  const pickImageNative = async () => {\n"
        "    if (!db || uploading) return;\n"
        "    setImgErr('');\n"
        "    try {\n"
        "      const blob = await pickAdPhotoBlob();\n"
        "      if (!blob) return;\n"
        "      const file = new File([blob], 'ad.jpg', { type: blob.type || 'image/jpeg' });\n"
        "      await pickImage(file);\n"
        "    } catch {\n"
        "      const msg = 'تعذر فتح صور الموبايل. جرّب تاني.';\n"
        "      setImgErr(msg); setUploadState('error'); notifyE(msg);\n"
        "    }\n"
        "  };\n\n"
        "  const resetForm = () => { setForm(EMPTY); setImgErr(''); setImgOk(false); setLocalPreview(''); setUploadState('idle'); try { sessionStorage.removeItem(DRAFT_KEY); } catch { /* */ } };" % MARK,
        'SareeAds/resetForm')

# مسودة الفورم
s = sub(s, "  useEffect(() => { void load(); }, [load]);",
        "  useEffect(() => { void load(); }, [load]);\n"
        "  /* %s: استرجاع المسودة أول ما الشاشة تفتح */\n"
        "  useEffect(() => {\n"
        "    try {\n"
        "      const raw = sessionStorage.getItem(DRAFT_KEY);\n"
        "      if (!raw) return;\n"
        "      const d = JSON.parse(raw);\n"
        "      if (!d || typeof d !== 'object') return;\n"
        "      setForm(f => ({ ...f, ...d, id: '' }));\n"
        "      if (d.image_url) { setImgOk(true); setUploadState('ok'); }\n"
        "    } catch { /* مسودة تالفة = بنبدأ من الأول */ }\n"
        "  }, []);\n"
        "  /* %s: حفظ المسودة مع أي تغيير */\n"
        "  useEffect(() => {\n"
        "    try {\n"
        "      const empty = !form.merchant_id && !form.title && !form.subtitle && !form.image_url && !form.starts_at;\n"
        "      if (empty) sessionStorage.removeItem(DRAFT_KEY);\n"
        "      else sessionStorage.setItem(DRAFT_KEY, JSON.stringify({ ...form, id: '' }));\n"
        "    } catch { /* */ }\n"
        "  }, [form]);" % (MARK, MARK),
        'SareeAds/draftEffects')

# واجهة الصورة: معاينة + سطر حالة
old_img_block = """          <div className="saree-ads-actions">
            <button type="button" className="outline" disabled={uploading || busy} onClick={() => { if (isNativeApp()) void pickImageNative(); else fileRef.current?.click(); }}>
              {form.image_url ? 'تغيير الصورة' : 'ارفع صورة'}
            </button>"""
new_img_block = """          {/* %s: معاينة فورية + سطر حالة واضح تحت الصورة */}
          {(localPreview || form.image_url) && (
            <img
              src={localPreview || form.image_url || ''}
              alt="معاينة صورة الإعلان"
              className="saree-ads-thumb"
              style={{ display: 'block', width: '100%%', maxHeight: 160, objectFit: 'cover', borderRadius: 12, border: '1px solid #E3E9EF' }}
            />
          )}
          <div className="saree-ads-actions">
            <button type="button" className="outline" disabled={uploading || busy} onClick={() => { if (isNativeApp()) void pickImageNative(); else fileRef.current?.click(); }}>
              {uploadState === 'uploading' ? 'بيترفع…' : (form.image_url || localPreview) ? 'تغيير الصورة' : 'ارفع صورة'}
            </button>""" % MARK

s = sub(s, old_img_block, new_img_block, 'SareeAds/previewBlock')

# سطر الحالة تحت الأزرار
s = sub(s, """          </div>
        </div>
        <small className="muted">{form.placement === 'hero'""",
        """          </div>
          {/* %s: حالة الرفع بالعربي */}
          {uploadState === 'uploading' && <small className="muted" role="status">بتترفع… استنى لحد ما تخلص.</small>}
          {uploadState === 'ok' && <small style={{ color: '#1B6B36', fontWeight: 700 }} role="status">اترفعت ✓</small>}
          {uploadState === 'error' && <small style={{ color: '#9B2C2C', fontWeight: 700 }} role="status">الرفع فشل — {imgErr || 'جرّب تاني'}</small>}
        </div>
        <small className="muted">{form.placement === 'hero'""" % MARK,
        'SareeAds/statusLine')

# شيل سطر «الصورة الجديدة اتجهزت» القديم — بقى مكرر مع سطر الحالة الجديد
old_ok = """        {imgOk && !uploading && <small style={{ color: '#1B6B36', fontWeight: 700 }}>الصورة الجديدة اتجهزت — دوس «حفظ التعديل» عشان تتحفظ.</small>}"""
if old_ok in s:
    s = s.replace(old_ok, "", 1)

# شيل المعاينة القديمة (كانت صورة تانية تحت الصورة الجديدة)
old_prev = '            <img src={form.image_url} alt="معاينة صورة الإعلان" className="saree-ads-preview" />\n'
if old_prev in s:
    s = s.replace(old_prev, '', 1)

wr(ADS, s)
print('419: instant preview + status line + JPEG re-encode + native picker + draft autosave')
