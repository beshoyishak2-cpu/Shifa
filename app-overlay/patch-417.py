#!/usr/bin/env python3
"""417: PART A - no raw English/DB error text reaches a screen (Arabic sentence, raw text goes
to the console). PART B - a home tile shows only when a real active store backs it, and it comes
back by itself the moment a store exists. Idempotent: re-running changes nothing."""
from pathlib import Path

SRC = Path('src')
changed = []


def rep(name, old, new, count=1):
    p = SRC / name
    s = p.read_text(encoding='utf-8')
    if new in s:
        return False
    n = s.count(old)
    if n != count:
        raise SystemExit(f'patch-417: expected {count} of {old[:70]!r} in {name}, found {n}')
    s = s.replace(old, new, count)
    p.write_text(s, encoding='utf-8')
    changed.append(name)
    return True


def add_import(name, line):
    p = SRC / name
    s = p.read_text(encoding='utf-8')
    if line in s:
        return False
    p.write_text(line + '\n' + s, encoding='utf-8')
    changed.append(name)
    return True


# ---------------------------------------------------------------- PART A: one logger
AR = SRC / 'lib' / 'arErrors.ts'
s = AR.read_text(encoding='utf-8')
if 'export function arErr(' not in s:
    s = s.rstrip('\n') + """

const SEEN = new WeakSet<object>();

/**
 * 417: the same Arabic sentence as arError, but the raw English/DB text is written to the
 * console first so support can still see exactly what the database said. `where` is a short
 * tag for the screen that failed. Nothing English is returned.
 */
export function arErr(e: AnyErr, where = ''): string {
  try {
    const tag = '[saree' + (where ? ':' + where : '') + ']';
    const code = codeOf(e) || '-';
    const raw = typeof e === 'string'
      ? e
      : String((e && (e.message ?? e.error_description ?? e.error ?? e.reason)) ?? e ?? '');
    console.error(tag, 'code=' + code, raw, e);
  } catch { /* logging must never break the screen */ }
  return arError(e);
}
"""
    AR.write_text(s, encoding='utf-8')
    changed.append('lib/arErrors.ts')

# arError logs once per error object, so every existing caller keeps working unchanged
s = AR.read_text(encoding='utf-8')
if "'[saree:err]'" not in s:
    old_body = "  let msg = String(e.message ?? e.error_description ?? e.error ?? e.reason ?? '').trim();"
    new_body = ("  if (typeof e === 'object' && e !== null && !SEEN.has(e)) {\n"
                "    SEEN.add(e);\n"
                "    try { console.error('[saree:err]', codeOf(e) || '-', String(e.message ?? e.error ?? e.reason ?? '')); } catch { /* */ }\n"
                "  }\n"
                + old_body)
    if old_body not in s:
        raise SystemExit('patch-417: arError body anchor missing')
    AR.write_text(s.replace(old_body, new_body, 1), encoding='utf-8')
    if 'lib/arErrors.ts' not in changed:
        changed.append('lib/arErrors.ts')

# ---------------------------------------------------------------- PART A: raw call sites
IMP = "import { arErr } from './lib/arErrors';"

# order chat
add_import('SareeOrderChat.tsx', IMP)
rep('SareeOrderChat.tsx', "setNote('تعذر تحميل الرسائل: ' + String(error.message || ''))",
    "setNote('تعذر تحميل الرسائل: ' + arErr(error, 'chat-load'))")
rep('SareeOrderChat.tsx', "setNote('الرسالة ما اتبعتتش: ' + String(error.message || ''))",
    "setNote('الرسالة ما اتبعتتش: ' + arErr(error, 'chat-send'))")

# delivery proof photo
add_import('SareeProofPhoto.tsx', IMP)
rep('SareeProofPhoto.tsx', "setNote('الصورة ما اترفعتش: ' + String(up.error.message || ''))",
    "setNote('الصورة ما اترفعتش: ' + arErr(up.error, 'proof-upload'))")
rep('SareeProofPhoto.tsx', "setNote('الصورة ما اتسجلتش على الطلب: ' + String(ins.error.message || ''))",
    "setNote('الصورة ما اتسجلتش على الطلب: ' + arErr(ins.error, 'proof-save'))")
rep('SareeProofPhoto.tsx', "setNote(setupMissing(error) ? SETUP_HINT : 'تعذر جلب الصورة: ' + String(error.message || ''))",
    "setNote(setupMissing(error) ? SETUP_HINT : 'تعذر جلب الصورة: ' + arErr(error, 'proof-fetch'))")

# merchant area picker
add_import('SareeAreaPick.tsx', IMP)
rep('SareeAreaPick.tsx', "setMsg(String(error.message || 'تعذّر الحفظ').slice(0, 140))",
    "setMsg(arErr(error, 'area-save').slice(0, 140))")

# change password
add_import('SareeChangePassword.tsx', IMP)
rep('SareeChangePassword.tsx', "setErr(String((e && e.message) || 'تعذر تغيير كلمة السر. جرّب تاني.'))",
    "setErr(arErr(e, 'password'))")

# google sign-in phone step
add_import('SareeGoogleAuth.tsx', IMP)
rep('SareeGoogleAuth.tsx', "setErr(e instanceof Error ? e.message : 'تعذر حفظ الرقم')",
    "setErr(arErr(e, 'google-phone'))")

# captain verification
rep('SareeCaptain.tsx', "setNote('تعذر اعتماد المندوب: ' + [(error as any)?.message, (error as any)?.hint, (error as any)?.code].filter(Boolean).join(' | '))",
    "setNote('تعذر اعتماد المندوب: ' + arErr(error, 'captain-verify'))")
if IMP not in (SRC / 'SareeCaptain.tsx').read_text(encoding='utf-8'):
    rep('SareeCaptain.tsx', "import { arError, arText } from './lib/arErrors';",
        "import { arError, arErr, arText } from './lib/arErrors';")

# ops panel performance numbers
rep('SareeOperationsPanel.tsx', "setPerfErr(String(error.message || 'تعذر تحميل أرقام الأداء'))",
    "setPerfErr(arErr(error, 'perf-load'))")
rep('SareeOperationsPanel.tsx', "setPerfErr(String((e && e.message) || e || 'تعذر تحميل أرقام الأداء'))",
    "setPerfErr(arErr(e, 'perf-load'))")
rep('SareeOperationsPanel.tsx', "import { arText } from './lib/arErrors';",
    "import { arErr, arText } from './lib/arErrors';")

# ads
add_import('SareeAds.tsx', IMP)
rep('SareeAds.tsx', "(e instanceof Error ? e.message : 'خطأ')", "arErr(e, 'ads')", count=5)
rep('SareeAds.tsx', "throw new Error(error.message || 'الرفع ماحصلش')",
    "throw new Error(arErr(error, 'ads-upload'))")

# settings read diagnostics
for v in ('dr', 'ds', 'ac', 'cfg', 'ds2', 'ac2'):
    rep('SareeSettings.tsx', "String(%s.error.message || '')" % v,
        "arErr(%s.error, 'settings-read')" % v)
rep('SareeSettings.tsx', "import { arError, arText } from './lib/arErrors';",
    "import { arError, arErr, arText } from './lib/arErrors';")

# money warning save
add_import('SareeMoney.tsx', IMP)
rep('SareeMoney.tsx', "setMsg(String((e as Error).message || 'تعذّر الحفظ').slice(0, 120))",
    "setMsg(arErr(e, 'money-warn').slice(0, 120))")

# advanced admin runner
add_import('SareeAdvancedAdmin.tsx', IMP)
rep('SareeAdvancedAdmin.tsx', "say((e as Error).message||'حدث خطأ')", "say(arErr(e, 'admin'))")

# location address autofill / sync
add_import('LocationSystem.tsx', IMP)
rep('LocationSystem.tsx', "setError(e?.message||'تعذر استخراج العنوان تلقائيًا؛ يمكنك إدخاله يدويًا.')",
    "setError(arErr(e, 'address-autofill'))")
rep('LocationSystem.tsx', "setError('تم الاحتفاظ بالعنوان على هذا الجهاز، لكن لم يُزامن مع حسابك: '+(e as Error).message)",
    "setError('تم الاحتفاظ بالعنوان على هذا الجهاز، لكن لم يُزامن مع حسابك: '+arErr(e, 'address-sync'))")

# saved addresses
add_import('SareeAddresses.tsx', IMP)
rep('SareeAddresses.tsx', "notify('مقدرناش نحذف العنوان: ' + String(e?.message || e), 'err')",
    "notify('مقدرناش نحذف العنوان: ' + arErr(e, 'address-delete'), 'err')")
rep('SareeAddresses.tsx', "notify('مقدرناش نحفظ العنوان: ' + String(e?.message || e), 'err')",
    "notify('مقدرناش نحفظ العنوان: ' + arErr(e, 'address-save'), 'err')")
rep('SareeAddresses.tsx', "notify('مقدرناش نغيّر الافتراضي: ' + String(e?.message || e), 'err')",
    "notify('مقدرناش نغيّر الافتراضي: ' + arErr(e, 'address-default'), 'err')")

# app: photo upload toast
rep('App.tsx', "notifyE('تعذر رفع الصورة: '+(e?.message||'خطأ غير معروف'))",
    "notifyE('تعذر رفع الصورة: '+sareeErr(e))")

# ---------------------------------------------------------------- PART B: tiles follow data
HELPER = ("// 417: قسم في الرئيسية بيظهر بس لما يكون في متجر شغّال بيقدّمه — القرار من البيانات نفسها،\n"
          "// فالقسم بيرجع لوحده أول ما يفتح متجر فيه. الخدمات (مشاوير/الأطباء) مش متجر فمش داخلة القاعدة.\n"
          "const S3_TILE_SERVICES:Record<string,boolean>={restaurant:true,home_kitchen:true,grocery:true,vegetables:true,cafe:true,pharmacy:true};\n"
          "const s3TileHasStores=(id:string,rows:any[])=>{const t=normService(id);if(!S3_TILE_SERVICES[t])return true;return (rows||[]).some((r:any)=>r&&normService(r.type)===t)};\n")

s = (SRC / 'App.tsx').read_text(encoding='utf-8')
if 's3TileHasStores' not in s:
    line227 = [l for l in s.split('\n') if l.startswith('const DEFAULT_TILES=')][0]
    if line227 not in s:
        raise SystemExit('patch-417: DEFAULT_TILES line missing')
    s = s.replace(line227, line227 + '\n' + HELPER, 1)
    (SRC / 'App.tsx').write_text(s, encoding='utf-8')
    if 'App.tsx' not in changed:
        changed.append('App.tsx')

rep('App.tsx', ".filter(x=>x.id!=='doctors'||doctorsLive).map(x=>",
    ".filter(x=>x.id!=='doctors'||doctorsLive).filter(x=>(!catalogDone||catalogFailed)||s3TileHasStores(String(x.id),stores)).map(x=>")
rep('App.tsx', "((h.service_type||h.key)!=='doctors'||doctorsLive))",
    "((h.service_type||h.key)!=='doctors'||doctorsLive)&&((!catalogDone||catalogFailed)||s3TileHasStores(String(h.service_type||h.key),stores)))")

# ------------------------------------------- PART C: the inline on-orange text token
# The palette work moved these to the shared token so dark mode keeps the same contrast;
# build 409 shipped the CSS rules but not these inline styles. Same values, one build.
for f in ('SareeOperationsPanel.tsx', 'PrivateTripMap.tsx'):
    q = SRC / f
    t = q.read_text(encoding='utf-8')
    if "color:'#0A2550'" in t:
        q.write_text(t.replace("color:'#0A2550'", "color:'var(--sx1)'"), encoding='utf-8')
        if f not in changed:
            changed.append(f)

# ---------------------------------------------------------------- test for 417
T = Path('tests/build417.test.cjs')
T.write_text("""const test=require('node:test');const assert=require('node:assert');const fs=require('fs');const path=require('path');
const root=path.join(__dirname,'..');const read=(f)=>fs.readFileSync(path.join(root,'src',f),'utf8');
test('417 arErr logs the raw error and returns Arabic',()=>{const m=read('lib/arErrors.ts');assert.ok(m.includes('export function arErr'),'arErr export');assert.ok(m.includes("console.error(tag, 'code=' + code, raw, e)"),'raw error logged');assert.ok(m.includes('return arError(e);'),'returns Arabic sentence');});
test('417 no screen interpolates a raw db message into its own text',()=>{for(const f of ['SareeOrderChat.tsx','SareeProofPhoto.tsx','SareeAreaPick.tsx','SareeAds.tsx','SareeAddresses.tsx','LocationSystem.tsx','SareeCaptain.tsx']){const s=read(f);assert.ok(!/String\\(\\w+\\.?\\w*\\.message/.test(s),'raw .message left in '+f);assert.ok(s.includes('arErr('),'arErr used in '+f);}});
test('417 home tiles are driven by real store data',()=>{const a=read('App.tsx');assert.ok(a.includes('const s3TileHasStores='),'tile rule present');assert.ok(a.includes(".filter(x=>(!catalogDone||catalogFailed)||s3TileHasStores(String(x.id),stores))"),'tile filter applied');assert.ok(a.includes("const S3_TILE_SERVICES:Record<string,boolean>={restaurant:true,home_kitchen:true,grocery:true,vegetables:true,cafe:true,pharmacy:true};"),'store-backed sections listed');assert.ok(!/S3_TILE_SERVICES:Record<string,boolean>=\\{[^}]*errand/.test(a),'errand is a service, never hidden');});
""", encoding='utf-8')

print('patch-417 applied:', ', '.join(dict.fromkeys(changed)) or 'nothing to do')
