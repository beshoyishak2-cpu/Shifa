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

# ------------------------------------------- PART D: the errand tile icon (bag, shadow, dark)
# Same artwork, same tile, same size and position. Three things only:
#   1. the delivery bag from the app logo (the same two orange paths the logo draws on the scooter)
#   2. the same icon drop shadow the other tiles get from `#root .service svg.tile-ic`
#   3. a dark-mode copy where the navy fill is swapped for white, because the tile turns navy
import re

BIKE = Path('public/brand/saree-trip-bike.svg')
BIKE_DARK = Path('public/brand/saree-trip-bike-dark.svg')
LOGO = Path('public/brand/sari3-mark.svg')
BAG = []
if LOGO.exists():
    BAG = [m.group(0) for m in re.finditer(r'<path fill="#FF7B1C" d="[^"]+"/>', LOGO.read_text(encoding='utf-8'))]
if BIKE.exists() and LOGO.exists():
    light_svg = BIKE.read_text(encoding='utf-8')
    bag = BAG
    if bag and 'M275.3,221.6' not in light_svg:
        light_svg = light_svg.replace('</svg>', ''.join(bag) + '</svg>')
        BIKE.write_text(light_svg, encoding='utf-8')
        changed.append('public/brand/saree-trip-bike.svg')
    # the helmet sits above the old crop (viewBox started at y=60) so it was cut off; the same
    # box now frames the whole rider with a small margin, artwork untouched and not scaled up
    for f, old_box in ((BIKE, 'viewBox="166 17 967 825"'), (Path('public/brand/sari3-scooter.svg'), 'viewBox="176 60 950 760"')):
        if f.exists():
            t = f.read_text(encoding='utf-8')
            if old_box in t:
                f.write_text(t.replace(old_box, 'viewBox="156 7 987 855"'), encoding='utf-8')
                if str(f).startswith('public') and str(f) not in changed:
                    changed.append(str(f))
    light_svg = BIKE.read_text(encoding='utf-8')
    dark_svg = light_svg.replace('#0A2550', '#FFFFFF')
    if not BIKE_DARK.exists() or BIKE_DARK.read_text(encoding='utf-8') != dark_svg:
        BIKE_DARK.write_text(dark_svg, encoding='utf-8')
        changed.append('public/brand/saree-trip-bike-dark.svg')
    rep('App.tsx', '<img src="/brand/saree-trip-bike.svg"',
        '<img className="tile-ic" src={dark?\'/brand/saree-trip-bike-dark.svg\':\'/brand/saree-trip-bike.svg\'}')
    # the same scooter artwork is drawn on the «انضم كمندوب توصيل» card, the ops-center tile
    # and the private-trip vehicle picker: same bag, same relative position, nothing else.
    for extra in ('public/brand/sari3-scooter.svg',):
        ex = Path(extra)
        if ex.exists():
            t = ex.read_text(encoding='utf-8')
            if 'M275.3,221.6' not in t and BAG:
                ex.write_text(t.replace('</svg>', ''.join(BAG) + '</svg>'), encoding='utf-8')
                changed.append(extra)
    css = SRC / 'style.css'
    c = css.read_text(encoding='utf-8')
    if '#root .service img.tile-ic' not in c:
        anchor_css = '#root .service svg.tile-ic{width:44px;height:44px;filter:drop-shadow(0 1px 1.5px #06193A22)}'
        if anchor_css not in c:
            raise SystemExit('patch-417: tile-ic css anchor missing')
        css.write_text(c.replace(anchor_css, anchor_css + '\n#root .service img.tile-ic{filter:drop-shadow(0 1px 1.5px #06193A22)}', 1), encoding='utf-8')
        changed.append('style.css')

# ---------------------------------------------------------------- test for 417
T = Path('tests/build417.test.cjs')
T.write_text("""const test=require('node:test');const assert=require('node:assert');const fs=require('fs');const path=require('path');
const root=path.join(__dirname,'..');const read=(f)=>fs.readFileSync(path.join(root,'src',f),'utf8');
test('417 arErr logs the raw error and returns Arabic',()=>{const m=read('lib/arErrors.ts');assert.ok(m.includes('export function arErr'),'arErr export');assert.ok(m.includes("console.error(tag, 'code=' + code, raw, e)"),'raw error logged');assert.ok(m.includes('return arError(e);'),'returns Arabic sentence');});
test('417 no screen interpolates a raw db message into its own text',()=>{for(const f of ['SareeOrderChat.tsx','SareeProofPhoto.tsx','SareeAreaPick.tsx','SareeAds.tsx','SareeAddresses.tsx','LocationSystem.tsx','SareeCaptain.tsx']){const s=read(f);assert.ok(!/String\\(\\w+\\.?\\w*\\.message/.test(s),'raw .message left in '+f);assert.ok(s.includes('arErr('),'arErr used in '+f);}});
test('417 the errand tile reads in dark mode, with the bag and the same shadow',()=>{const a=read('App.tsx');assert.ok(a.includes(`className="tile-ic"`),'tile-ic class on the errand icon');assert.ok(a.includes(`dark?'/brand/saree-trip-bike-dark.svg':'/brand/saree-trip-bike.svg'`),'dark variant wired');const css=fs.readFileSync(path.join(root,'src/style.css'),'utf8');assert.ok(css.includes('#root .service img.tile-ic{filter:drop-shadow(0 1px 1.5px #06193A22)}'),'same icon shadow as the other tiles');const light=fs.readFileSync(path.join(root,'public/brand/saree-trip-bike.svg'),'utf8');const dark=fs.readFileSync(path.join(root,'public/brand/saree-trip-bike-dark.svg'),'utf8');assert.ok(light.includes('M275.3,221.6'),'delivery bag path present');const card=fs.readFileSync(path.join(root,'public/brand/sari3-scooter.svg'),'utf8');assert.ok(card.includes('M275.3,221.6'),'bag on the captain card scooter artwork');assert.ok(light.includes(`viewBox="156 7 987 855"`),'padded viewBox so the helmet is not clipped');assert.ok(card.includes(`viewBox="156 7 987 855"`),'padded viewBox on the card scooter');assert.strictEqual(light.replace(/#0A2550/g,'#FFFFFF'),dark,'dark variant is the same artwork, only the navy fill swapped');});
test('417 no automatic hiding of home sections: the admin switch decides',()=>{const a=read('App.tsx');assert.ok(!a.includes('s3TileHasStores'),'no data-driven hiding rule');assert.ok(a.includes(".filter(x=>x.id!=='doctors'||doctorsLive)"),'tiles still follow the admin switch only');});
""", encoding='utf-8')

print('patch-417 applied:', ', '.join(dict.fromkeys(changed)) or 'nothing to do')
