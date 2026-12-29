#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
509 — إعلانات الأدمن: مكان الإعلان، صورة تتحول لـJPEG قبل الرفع، وشيل بانر التطبيق.

١) SareeAds.tsx
   - سطر التشخيص بقى يعرض نص الخطأ الخام من التخزين (مش الرسالة العربية بس).
   - رفع صورة الإعلان: تحويل لـJPEG على الجهاز (أقصى 1600 بكسل، جودة 0.85، خلفية بيضا)
     مسار واحد للموبايل والويب، والحد المحلي 5 ميجا (سقف البكت product-images) بدل 15.
     لو التحويل فشل ونوع الملف مسموح على البكت بنرفع الأصل، وإلا رسالة واضحة.
   - شيل بانل «بانر التطبيق» وسويتشه (بشوي: «شيل بنر التطبيق خالص»).
   - تلميح مقاس البانر: 1.85:1 — 1014×548 (كارت الرئيسية في 508 بقى 1.85:1 من 481).
٢) App.tsx
   - شيل كارت البانر الأساسي «أهلاً بك في سريع» من الكاروسيل خالص.
   - heroTotal = عدد الإعلانات، والكاروسيل والنقط بيتخفوا لو مفيش إعلان شغال.
   - رجّع زر «التوصيل لـ / حدد مكانك» في هيدر الرئيسية فوق مربع البحث (شكل 481).
٣) الاختبارات: build418/build421 على السلوك الجديد.
   Idempotent.
"""
from __future__ import annotations

import pathlib
import sys

ROOT = pathlib.Path('.')
ADS = ROOT / 'src' / 'SareeAds.tsx'
APP = ROOT / 'src' / 'App.tsx'
T418 = ROOT / 'tests' / 'build418.test.cjs'
T421 = ROOT / 'tests' / 'build421.test.cjs'
MARK = 's3-ads-509'


def rd(p: pathlib.Path) -> str:
    return p.read_text(encoding='utf-8')


def wr(p: pathlib.Path, s: str) -> None:
    p.write_text(s, encoding='utf-8')


def sub(s: str, old: str, new: str, where: str, count: int = 1) -> str:
    if old not in s:
        raise SystemExit('509: anchor missing in %s: %s' % (where, old[:90]))
    return s.replace(old, new, count)


# =====================================================================
# ١) SareeAds.tsx
# =====================================================================
s = rd(ADS)
if MARK in s:
    print('509: SareeAds already patched')
else:
    # ١أ) الحد المحلي = سقف البكت (5 ميجا)
    s = sub(s,
            '/* حد التخزين على الـbucket (product-images) — بنقوله بالعربي بدل خطأ إنجليزي */\nconst MAX_IMAGE_MB = 15;',
            '/* %s: سقف التخزين على الـbucket (product-images) = 5 ميجا — بنرفع JPEG مضغوط فمش بنقرب منه */\nconst MAX_IMAGE_MB = 5;\nconst AD_JPEG_MAX_PX = 1600;\nconst AD_JPEG_QUALITY = 0.85;' % MARK,
            'ads/maxmb')

    # ١ب) دالة تحويل الصورة لـJPEG على الجهاز (canvas) — قبل uploadErrorAr
    helper = """/* %s: أي صورة بتتحول لـJPEG على الجهاز قبل الرفع (HEIC/PNG/WebP/أي مقاس).
   أقصى ضلع 1600 بكسل، جودة 0.85، وخلفية بيضا عشان الشفافية متبقاش سودة. */
async function adReencodeToJpeg(blob: Blob): Promise<Blob> {
  const src: any = await new Promise((resolve, reject) => {
    const url = URL.createObjectURL(blob);
    const img = new Image();
    img.onload = () => { URL.revokeObjectURL(url); resolve(img); };
    img.onerror = () => { URL.revokeObjectURL(url); reject(new Error('decode')); };
    img.src = url;
  });
  const w = Number(src.naturalWidth || src.width) || 0;
  const h = Number(src.naturalHeight || src.height) || 0;
  if (!w || !h) throw new Error('decode');
  const scale = Math.min(1, AD_JPEG_MAX_PX / Math.max(w, h));
  const cw = Math.max(1, Math.round(w * scale));
  const ch = Math.max(1, Math.round(h * scale));
  const canvas = document.createElement('canvas');
  canvas.width = cw;
  canvas.height = ch;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw new Error('decode');
  ctx.fillStyle = '#fff';
  ctx.fillRect(0, 0, cw, ch);
  ctx.drawImage(src, 0, 0, cw, ch);
  const out = await new Promise<Blob | null>(res => { try { canvas.toBlob(b => res(b), 'image/jpeg', AD_JPEG_QUALITY); } catch { res(null); } });
  if (!out || !out.size) throw new Error('encode');
  return out;
}

// بيحوّل أخطاء الرفع الشائعة لعربي مفهوم""" % MARK
    s = sub(s, '// بيحوّل أخطاء الرفع الشائعة لعربي مفهوم', helper, 'ads/helper')

    # ١ج) handleBlob: تحويل قبل الرفع + حد 5 ميجا + نص الخطأ الخام
    old_head = """  /* 426: رفع الملف الأصلي زي ما هو — مفيش أي تحويل على الجهاز */
  const handleBlob = async (blob: Blob, name: string, type: string, preview: string) => {
    if (!db) return;
    setFormErr('');
    setOkMsg('');
    setLocalPreview(preview);
    const cleanType = String(type || 'image/jpeg').toLowerCase();
    const ext = cleanType.includes('png') ? 'png' : cleanType.includes('webp') ? 'webp' : cleanType.includes('heic') ? 'heic' : cleanType.includes('heif') ? 'heif' : 'jpg';
    setPickInfo(name + ' · ' + sizeText(blob.size) + ' · ' + (cleanType || 'نوع غير معروف'));
    setUploadState('uploading');
    const mb = blob.size / (1024 * 1024);
    if (mb > MAX_IMAGE_MB) {
      const msg = 'الصورة كبيرة (' + (Math.round(mb * 10) / 10) + ' ميجا) والحد الأقصى ' + MAX_IMAGE_MB + ' ميجا. اختار صورة أصغر.';
      setFormErr(msg); setUploadState('error');
      return;
    }
    setUploading(true);
    try {
      const path = `ads/${crypto.randomUUID()}.${ext}`;
      const uploadPromise = db.storage.from('product-images').upload(path, blob, { contentType: cleanType || 'image/jpeg', upsert: false, cacheControl: '3600' });"""
    new_head = """  /* %s: بنحوّل الصورة لـJPEG على الجهاز الأول، وبعدها بنرفع الناتج */
  const handleBlob = async (blob: Blob, name: string, type: string, preview: string) => {
    if (!db) return;
    setFormErr('');
    setOkMsg('');
    setLocalPreview(preview);
    const cleanType = String(type || 'image/jpeg').toLowerCase();
    setPickInfo(name + ' · ' + sizeText(blob.size) + ' · ' + (cleanType || 'نوع غير معروف'));
    setUploadState('uploading');
    setUploading(true);
    let out: Blob = blob;
    let outType = cleanType || 'image/jpeg';
    let outExt = cleanType.includes('png') ? 'png' : cleanType.includes('webp') ? 'webp' : 'jpg';
    try {
      out = await adReencodeToJpeg(blob);
      outType = 'image/jpeg';
      outExt = 'jpg';
    } catch {
      /* التحويل فشل (HEIC غالبًا) — لو النوع مسموح على البكت بنرفع الأصل */
      if (!/^image\\/(jpeg|png|webp)$/.test(outType)) {
        setUploadState('error');
        setUploading(false);
        setFormErr('الصورة صيغتها ' + (cleanType || 'غير معروفة') + ' والتليفون مش قادر يحوّلها. اختار صورة JPG أو PNG.');
        setPickInfo(name + ' · ' + sizeText(blob.size) + ' · ' + (cleanType || 'نوع غير معروف') + ' · التحويل فشل');
        return;
      }
    }
    const mb = out.size / (1024 * 1024);
    if (mb > MAX_IMAGE_MB) {
      setUploading(false);
      setUploadState('error');
      setFormErr('الصورة كبيرة (' + (Math.round(mb * 10) / 10) + ' ميجا) والحد الأقصى ' + MAX_IMAGE_MB + ' ميجا. اختار صورة أصغر.');
      return;
    }
    setPickInfo(name + ' · بعد التحويل ' + sizeText(out.size) + ' · ' + outType);
    try {
      const path = `ads/${crypto.randomUUID()}.${outExt}`;
      const uploadPromise = db.storage.from('product-images').upload(path, out, { contentType: outType, upsert: false, cacheControl: '3600' });""" % MARK
    s = sub(s, old_head, new_head, 'ads/handleBlob')

    # ١د) رسالة الفشل: عربية + النص الخام
    old_err = """    } catch (e) {
      const msg = uploadErrorAr(e instanceof Error ? e.message : String(e || ''));
      setFormErr('تعذر رفع الصورة: ' + msg);
      setUploadState('error');
    } finally {"""
    new_err = """    } catch (e) {
      const raw = e instanceof Error ? e.message : String(e || '');
      setFormErr('تعذر رفع الصورة: ' + uploadErrorAr(raw) + (raw ? ' — ' + raw : ''));
      setPickInfo((name || 'الصورة') + ' · ' + (raw || 'خطأ غير معروف'));
      setUploadState('error');
    } finally {""" % ()
    s = sub(s, old_err, new_err, 'ads/errmsg')

    # ١هـ) شيل بانل «بانر التطبيق» من الفورم
    panel_start = """      <section className="panel form-panel">
        <div className="saree-ads-head">
          <div>
            <h2>بانر التطبيق</h2>"""
    i = s.find(panel_start)
    if i >= 0:
        end_anchor = """      <section className="panel form-panel">
        <h2>{form.id ? 'تعديل إعلان' : 'إعلان جديد'}</h2>"""
        j = s.find(end_anchor, i)
        if j < 0:
            raise SystemExit('509: app-banner panel end anchor missing')
        s = s[:i] + s[j:]
        print('509: «بانر التطبيق» panel removed from the ads screen')
    else:
        print('509: app-banner panel already absent')

    # ١و) شيل state/effect/toggleAppBanner
    a = s.find('  /* s3-app-banner-428:')
    if a >= 0:
        b = s.find('  const toggleGlobal = async () => {', a)
        if b < 0:
            raise SystemExit('509: toggleGlobal anchor missing after app-banner block')
        s = s[:a] + s[b:]
        print('509: app-banner state/effect/toggle removed')
    else:
        print('509: app-banner state already absent')

    # ١ز) تلميح المقاس: 1.85:1 — 1014×548
    old_hint = """        <small className="muted">{form.placement === 'hero'
          ? 'دي صورة البانر الكامل. التطبيق بيعرضها على مقاس كارت الرئيسية بالظبط (1.68:1 زي 1200×714)، فلو نسبتك مختلفة الصورة بتتقص. سيب حوالي 7% مسافة فاضية حوالين أي كلام جوه الصورة.'
          : 'الصورة بتظهر جوه الإعلان في مكانه.'}</small>"""
    new_hint = """        <small className="muted">{form.placement === 'hero'
          ? 'دي صورة البانر الكامل. كارت الرئيسية نسبة 1.85:1 — يعني 1014×548 بكسل. لو نسبتك مختلفة الصورة بتتقص، فسيب حوالي 7% مسافة فاضية حوالين أي كلام جوه الصورة.'
          : 'الصورة بتظهر كاملة بنسبتها في مكانها — مفيش قص.'}</small>"""
    if old_hint in s:
        s = s.replace(old_hint, new_hint, 1)
        print('509: hero size hint -> 1.85:1 / 1014×548')
    elif 'الصورة بتظهر كاملة بنسبتها الأصلية في أي مكان — مفيش قص.' in s:
        s = s.replace('الصورة بتظهر كاملة بنسبتها الأصلية في أي مكان — مفيش قص.',
                      'الصورة بتظهر كاملة بنسبتها في مكانها — مفيش قص. (بانر الرئيسية نسبة 1.85:1 — 1014×548، ولو نسبتك مختلفة بيتقص.)', 1)
        print('509: 432 hint line corrected')
    else:
        print('509: hint already updated')

    s = s.replace('/* 426: اختيار الصورة', '/* %s: اختيار الصورة' % MARK, 1)
    wr(ADS, s)
    print('509: SareeAds.tsx updated')

# =====================================================================
# ٢) App.tsx
# =====================================================================
a = rd(APP)
if MARK in a:
    print('509: App.tsx already patched')
else:
    # ٢أ) شيل كارت البانر الأساسي
    i = a.find('<div className="saree-home-promo" style={showAppBanner?')
    if i < 0:
        i = a.find('<div className="saree-home-promo" data-hero-covered=')
    if i >= 0:
        j = a.find('{heroNow&&', i)
        if j < 0:
            raise SystemExit('509: heroNow anchor missing after the app banner card')
        a = a[:i] + a[j:]
        print('509: app banner card removed from the home carousel')
    else:
        print('509: app banner card already absent')

    # ٢ب) شيل appBannerOn/effect وheroTotal = عدد الإعلانات
    i = a.find('/* s3-app-banner-428:')
    if i >= 0:
        k = a.find('const heroSlides=heroAds.filter(adLive)', i)
        if k < 0:
            raise SystemExit('509: heroSlides anchor missing')
        a = a[:i] + '/* %s: الكاروسيل فيه إعلانات المتاجر بس — مفيش بانر تطبيق */\n ' % MARK + a[k:]
        end = 'const showAppBanner=appBannerOn||heroSlides.length===0;const heroTotal=heroSlides.length+(showAppBanner?1:0);'
        if end not in a:
            raise SystemExit('509: showAppBanner/heroTotal anchor missing')
        a = a.replace(end, 'const heroTotal=heroSlides.length;', 1)
        print('509: app banner state/effect removed, heroTotal = ads only')
    else:
        print('509: app banner state already absent')

    # ٢ج) لُف الكاروسيل والنقط في شرط وجود إعلانات
    if '{heroSlides.length>0&&<><div className="saree-hero-carousel"' not in a:
        a = sub(a, '<div className="saree-hero-carousel" onTouchStart=',
                '{heroSlides.length>0&&<><div className="saree-hero-carousel" onTouchStart=', 'app/carousel-open')
        a = sub(a, '</div>{heroSlides.length>0&&<div className="saree-hero-dots">',
                '</div><div className="saree-hero-dots">', 'app/carousel-dots')
        a = sub(a, ')}</div>}\n {role===\'customer\'&&<SareeCarnivalCard',
                ')}</div></>}\n {role===\'customer\'&&<SareeCarnivalCard', 'app/carousel-close')
        print('509: carousel and dots render only when an ad is live')

    # ٢د) aria-label النقط
    a = a.replace('aria-label={i<heroSlides.length?"إعلان "+(i+1):"بانر سريع"}', 'aria-label={"إعلان "+(i+1)}')

    # ٢هـ) زر «حدد مكانك» في الهيدر فوق البحث (شكل 481)
    old_brand = '<div className="brand s3h-brand"><img className="s3h-logo-word" src="/brand/sari3-word-w.png" alt="سريع"/><img className="s3h-logo-art" src="/brand/sari3-mark-w.svg" alt=""/></div>'
    if old_brand in a:
        a = a.replace(old_brand, '<SareeHomeLocButton/>', 1)
        print('509: home header shows «التوصيل لـ / حدد مكانك» above the search')
    elif '<SareeHomeLocButton/>' in a:
        print('509: home location button already in the header')
    else:
        raise SystemExit('509: home header brand anchor missing')

    if 'showAppBanner' in a:
        raise SystemExit('509: showAppBanner still referenced in App.tsx')

    wr(APP, a)
    print('509: App.tsx updated')

# =====================================================================
# ٣) الاختبارات
# =====================================================================
T418_TEXT = """const test=require('node:test');const assert=require('node:assert/strict');const fs=require('node:fs');const path=require('node:path');
const read=(p)=>fs.readFileSync(path.join(__dirname,'..',p),'utf8');
test('509 فورم الإعلان: مفيش re-mount، حد الصورة ٥ ميجا، ونص المقاس 1.85:1',()=>{
  const ads=read('src/SareeAds.tsx');
  const app=read('src/App.tsx');
  assert.ok(!app.includes("key={'s3ads-'"),'الإعلانات مابقتش بتتعاد تركيبها');
  assert.ok(ads.includes('onSoftRefresh(() => load()'),'بيتحمّل على السحب لتحت');
  assert.ok(ads.includes('const MAX_IMAGE_MB = 5;'),'حد الصورة ٥ ميجا (سقف البكت)');
  assert.ok(ads.includes('1014×548'),'نص المقاس 1.85:1 — 1014×548');
  assert.ok(!ads.includes('1200×714'),'المقاس القديم 1200×714 اتشال');
  assert.ok(ads.includes('نوع الملف مش مدعوم'),'رسالة عربية لنوع الملف المرفوض');
});
"""
T421_TEXT = """const test=require('node:test');const assert=require('node:assert/strict');const fs=require('node:fs');const path=require('node:path');
const read=(p)=>fs.readFileSync(path.join(__dirname,'..',p),'utf8');
test('509 صورة الإعلان: تحويل لـJPEG على الجهاز مسار واحد، معرض الجهاز على الموبايل، ونص الخطأ الخام',()=>{
  const ads=read('src/SareeAds.tsx');
  const mobile=read('src/lib/mobile.ts');
  assert.ok(ads.includes('adReencodeToJpeg'),'في تحويل لـJPEG على الجهاز');
  assert.ok(ads.includes("canvas.toBlob(b => res(b), 'image/jpeg', AD_JPEG_QUALITY)"),'التحويل بـcanvas لجودة JPEG');
  assert.ok(ads.includes('AD_JPEG_MAX_PX = 1600'),'أقصى ضلع 1600 بكسل');
  assert.ok(ads.includes('pickAdPhotoFile'),'الموبايل بيستخدم بلوجن الكاميرا الأصلي');
  assert.ok(mobile.includes('source: CameraSource.Photos'),'مسار المعرض بس (Photos)');
  assert.ok(ads.includes('type="file"'),'الويب لسه منتقي ملفات عادي');
  assert.ok(ads.includes("uploadState === 'error'"),'سطر حالة ثابت على الشاشة');
  assert.ok(ads.includes('role="alert"'),'الأخطاء نص ثابت مش توست');
  assert.ok(ads.includes('لسه محتاج صورة') && ads.includes('لسه محتاج متجر'),'سبب قفل زرار الحفظ مكتوب');
});
"""
wr(T418, T418_TEXT)
wr(T421, T421_TEXT)
print('509: tests build418/build421 updated')

# تحقق أخير
ads = rd(ADS)
app = rd(APP)
assert 'appBannerOn' not in ads, 'appBannerOn left in SareeAds'
assert 'بانر التطبيق' not in ads, 'app banner panel left in SareeAds'
assert 'adReencodeToJpeg' in ads
assert 'showAppBanner' not in app
assert '<SareeHomeLocButton/>' in app
assert 'const heroSlides=heroAds.filter(adLive)' in app, 'heroSlides definition missing'
assert 'saree-home-promo" data-hero-covered' not in app
# --- tests/source-smoke: the app banner is gone, so its assertions follow ---
SMOKE = ROOT / 'tests' / 'source-smoke.test.cjs'
if SMOKE.exists():
    t = SMOKE.read_text(encoding='utf-8')
    t = t.replace(
        "assert.ok(source.includes('className=\"saree-promo-art\"') && source.includes('src=\"/brand/sari3-mark-w.svg\"'));",
        "assert.ok(!source.includes('className=\"saree-promo-art\"'),'app banner artwork is gone');",
    )
    t = t.replace(
        "assert.equal((source.match(/className=\"saree-home-promo\"/g) || []).length, 1);",
        "assert.equal((source.match(/className=\"saree-home-promo\"/g) || []).length, 0);",
    )
    t = t.replace(
        "assert.ok(source.includes('أهلاً بك في سريع'));",
        "assert.ok(!source.includes('أهلاً بك في سريع'),'app banner copy removed');",
    )
    SMOKE.write_text(t, encoding='utf-8')
    print('509: source-smoke tests follow the removed app banner')

print('509: done')
