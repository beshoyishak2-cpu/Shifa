#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
418 — فورم الإعلانات: الحفظ بيرجّع وصور الآيفون مش بتترفع.

١) شاشات الأدمن اللي بتـre-mount كل ٤٥ ثانية (إعلانات/إعدادات/مناطق/أطباء) مابقتش
   تتـre-mount، وبقت بتعمل load() بنفسها على السحب-للتحديث من غير ما تمسح اللي مكتوب.
٢) input صورة الإعلان بقى يقبل JPG/PNG/WebP بس، وفي رسالة عربية واضحة لو النوع اترفض.
٣) حد الصورة في الفورم بقى ٥ ميجا (نفس حد البكت) بدل ١٢.
٤) نص مقاس البانر في الأدمن: 1.68:1 (1200×714) بدل 1.44:1، وجملة «يعرضها زي ما هي» اتصلحت.
   Idempotent.
"""
import pathlib, re, sys

ROOT = pathlib.Path('.')
SRC = ROOT / 'src'
APP = SRC / 'App.tsx'
ADS = SRC / 'SareeAds.tsx'
MARK = 's3-ads-form-418'


def rd(p):
    return p.read_text(encoding='utf-8')


def wr(p, s):
    p.write_text(s, encoding='utf-8')


def sub(s, old, new, where, count=1):
    if old not in s:
        raise SystemExit('418: anchor missing in %s: %s' % (where, old[:70]))
    return s.replace(old, new, count)


if MARK in rd(ADS):
    print('418: already applied')
    sys.exit(0)

# ---------- ١) App.tsx: شيل الـkey اللي بيعيد تركيب الشاشات كل ٤٥ ثانية ----------
a = rd(APP)
before = a
a = sub(a, "<SareeAds key={'s3ads-'+adminTick} db={supabase}",
        "<SareeAds db={supabase}", 'App.tsx/SareeAds')
a = sub(a, "<SareeSettings key={'s3set-'+adminTick}/>", "<SareeSettings/>", 'App.tsx/SareeSettings')
a = sub(a, "<SareeCities key={'s3cities-'+adminTick}/>", "<SareeCities/>", 'App.tsx/SareeCities')
a = sub(a, "<SareeDoctorsAdmin key={'s3docs-'+adminTick} notify=",
        "<SareeDoctorsAdmin notify=", 'App.tsx/SareeDoctorsAdmin')
if a != before:
    wr(APP, a)

# ---------- ٢) SareeAds.tsx ----------
s = rd(ADS)
s = sub(s, "import { arErr } from './lib/arErrors';",
        "import { arErr } from './lib/arErrors';\nimport { onSoftRefresh } from './sareeRefresh'; /* %s */" % MARK,
        'SareeAds/import')

# التحميل على السحب-للتحديث بدل إعادة التركيب
s = sub(s, "  useEffect(() => { void load(); }, [load]);",
        "  useEffect(() => { void load(); }, [load]);\n"
        "  /* %s: السحب لتحت بيحمّل تاني من غير ما يمسح اللي مكتوب في الفورم */\n"
        "  useEffect(() => onSoftRefresh(() => load().then(() => true).catch(() => false)), [load]);" % MARK,
        'SareeAds/listener')

# حد الصورة = حد البكت
s = sub(s, 'const MAX_IMAGE_MB = 12;', 'const MAX_IMAGE_MB = 5; /* %s: نفس حد بكت التخزين */' % MARK, 'SareeAds/limit')

# رسالة واضحة لنوع الملف المرفوض (بتوصل من السيرفر عربي كمان)
s = sub(s, "  const m = String(raw || '');\n  if (/row-level security",
        "  const m = String(raw || '');\n"
        "  if (/مش مدعوم|invalid_mime|heic|heif|not supported/i.test(m)) return 'نوع الصورة مش مدعوم. صوّرها JPG أو PNG (أو من إعدادات الكاميرا اختار «الأكثر توافقًا») وجرّب تاني.';\n"
        "  if (/row-level security", 'SareeAds/mimeMsg')

# فحص النوع قبل الرفع
s = sub(s, "    setUploading(true);\n    try {\n      const { blob, ext, type } = await shrinkImage(file);",
        "    /* %s: صور HEIC من الآيفون بتترفض من التخزين — بنقولها بالعربي قبل ما ترفع */\n"
        "    const okTypes = ['image/jpeg', 'image/png', 'image/webp'];\n"
        "    const ft = String(file.type || '').toLowerCase();\n"
        "    if (ft && okTypes.indexOf(ft) < 0) {\n"
        "      const msg = 'نوع الصورة مش مدعوم (' + ft + '). صوّرها كـ JPG أو PNG، أو من إعدادات الكاميرا اختار «الأكثر توافقًا»، وبعدين ارفعها تاني.';\n"
        "      setImgErr(msg); notifyE(msg);\n"
        "      if (fileRef.current) fileRef.current.value = '';\n"
        "      return;\n"
        "    }\n"
        "    setUploading(true);\n    try {\n      const { blob, ext, type } = await shrinkImage(file);" % MARK,
        'SareeAds/typeCheck')

# الـinput يقبل الأنواع المدعومة بس (الآيفون بيحوّل HEIC لـJPG لما الـaccept يستثنيه)
s = sub(s, 'accept="image/*"', 'accept="image/jpeg,image/png,image/webp"', 'SareeAds/accept')

# نص المقاس
m = re.search(r"'دي صورة البانر الكامل[^']*'", s)
if not m:
    raise SystemExit('418: hero hint not found')
new_hint = ("'دي صورة البانر الكامل. التطبيق بيعرضها على مقاس كارت الرئيسية بالظبط، فلو نسبتك مختلفة "
            "الصورة بتتقص: من الجنبين لو أعرض، ومن فوق وتحت لو أطول. مقاس مقترح 1.68:1 (زي 1200×714). "
            "سيب حوالي 7% مسافة فاضية من كل ناحية حوالين أي كلام أو زرار جوه الصورة، وحط أي كلام عايزه "
            "جوه الصورة نفسها.'")
s = s[:m.start()] + new_hint + s[m.end():]
wr(ADS, s)

# ---------- ٣) باقي شاشات الأدمن: تحميل بدل إعادة تركيب ----------
OTHERS = [
    ('SareeSettings.tsx', 'SareeSettings'),
    ('SareeCities.tsx', 'SareeCities'),
    ('SareeDoctorsAdmin.tsx', 'SareeDoctorsAdmin'),
]
for fname, tag in OTHERS:
    p = SRC / fname
    t = rd(p)
    if MARK in t:
        continue
    lines = t.split('\n')
    # أول سطر import
    idx = next(i for i, l in enumerate(lines) if l.startswith('import '))
    lines.insert(idx + 1, "import { onSoftRefresh } from './sareeRefresh'; /* %s */" % MARK)
    t = '\n'.join(lines)
    anchor = "  useEffect(() => { void load(); }, []);"
    if anchor not in t:
        raise SystemExit('418: load effect anchor missing in ' + fname)
    t = t.replace(anchor, anchor + "\n"
                  "  /* %s: السحب لتحت بيحمّل تاني من غير ما يمسح اللي مكتوب */\n"
                  "  useEffect(() => onSoftRefresh(() => load().then(() => true).catch(() => false)), []);" % MARK, 1)
    wr(p, t)


# ---------- ٤) تحديث اختبار 364 (كان بيثبت السلوك القديم) + اختبار للباتش ----------
tp = ROOT / 'tests' / 'c364.test.cjs'
t = tp.read_text(encoding='utf-8')
old_asserts = """  assert.ok(a.includes("key={'s3ads-'+adminTick}"),'الإعلانات بتتعاد تركيبها');
  assert.ok(a.includes("key={'s3set-'+adminTick}"),'الإعدادات بتتعاد تركيبها');
  assert.ok(a.includes("key={'s3cities-'+adminTick}"),'المناطق بتتعاد تركيبها');
  assert.ok(a.includes("key={'s3docs-'+adminTick}"),'الأطباء بيتعاد تركيبهم');"""
new_asserts = """  /* s3-ads-form-418: الشاشات مابقتش بتتعاد تركيبها كل ٤٥ ثانية (كانت بتمسح اللي مكتوب) */
  assert.ok(!a.includes("key={'s3ads-'"),'الإعلانات مابقتش بتتعاد تركيبها');
  assert.ok(!a.includes("key={'s3set-'"),'الإعدادات مابقتش بتتعاد تركيبها');
  assert.ok(!a.includes("key={'s3cities-'"),'المناطق مابقتش بتتعاد تركيبها');
  assert.ok(!a.includes("key={'s3docs-'"),'الأطباء مابقوش بيتعاد تركيبهم');
  ['SareeAds','SareeSettings','SareeCities','SareeDoctorsAdmin'].forEach(f=>{
    const s=read('src/'+f+'.tsx');
    assert.ok(s.includes('onSoftRefresh(() => load()'),f+' بيتحمّل على السحب لتحت');
  });"""
if old_asserts in t:
    tp.write_text(t.replace(old_asserts, new_asserts, 1), encoding='utf-8')

(RORO := ROOT / 'tests' / 'build418.test.cjs').write_text("""const test=require('node:test');const assert=require('node:assert/strict');const fs=require('node:fs');const path=require('node:path');
const read=(p)=>fs.readFileSync(path.join(__dirname,'..',p),'utf8');
test('418 فورم الإعلان: مفيش re-mount، حد ٥ ميجا، JPG/PNG/WebP، ونص المقاس الصح',()=>{
  const ads=read('src/SareeAds.tsx');
  const app=read('src/App.tsx');
  assert.ok(!app.includes("key={'s3ads-'"),'الإعلانات مابقتش بتتعاد تركيبها');
  assert.ok(ads.includes('onSoftRefresh(() => load()'),'بيتحمّل على السحب لتحت');
  assert.ok(ads.includes('const MAX_IMAGE_MB = 5;'),'حد الصورة ٥ ميجا زي البكت');
  assert.ok(ads.includes('accept="image/jpeg,image/png,image/webp"'),'الأنواع المدعومة بس');
  assert.ok(ads.includes('1.68:1'),'نص المقاس الصح');
  assert.ok(!ads.includes('1.44:1'),'النص الغلط اتشال');
  assert.ok(ads.includes('نوع الصورة مش مدعوم'),'رسالة عربية لنوع الملف المرفوض');
});
""", encoding='utf-8')

print('418: ads form fixed (no 45s remount, 5MB cap, JPG/PNG/WebP only, correct banner size text)')
