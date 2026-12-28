#!/usr/bin/env python3
"""440: الوضع الليلي في شاشات المندوب — الخلفية والكروت على بالِت الليل.

المشكلة: `src/sareeTheme.ts` (ملف .ts، مش .tsx) فيه لوحة الألوان القديمة: page/card/line كلهم
#0A2550 والبرتقالي #FF7B1C، فشاشة «أدائي» وباقي شاشات المندوب بالليل طلعت بلوك كحلي واحد
مفيهوش أي فواصل بين الخلفية والكروت. نفس المشكلة في `src/sareeDialog.ts` (النوافذ والتوست).

الإصلاح: نفس قيم style.css بالظبط — ليل: خلفية #0B101B، كارت #131B2E، خط #243049،
نص #F8FAFC، ثانوي #A9BCD6، برتقالي #FF5A1F، مسار #243049.
نهار: خلفية #F8FAFC، كارت #fff، خط #E3E9EF، نص #0F172A، ثانوي #5B6B7C، برتقالي #FF5A1F.
مفيش تغيير في التخطيط ولا المنطق. idempotent.
"""
from pathlib import Path
import re

SRC = Path('src')
THEME = SRC / 'sareeTheme.ts'
DIALOG = SRC / 'sareeDialog.ts'

DARK_OLD = """      page: '#0A2550', card: '#0A2550', line: '#0A2550', ink: '#F5F7FA', sub: '#C2CBD4',
      navy: '#0A2550', navy2: '#0A2550', orange: '#FF7B1C', onOrange: '#0A2550',
      soft: '#0A2550', field: '#0A2550', fieldTx: '#F5F7FA', track: '#0A2550',
      okBg: '#0C3B2A', okTx: '#8FE0B0', errBg: '#3D1B1B', errTx: '#FFB4B4', warnBg: '#3A2E12', warnTx: '#F0D69A'"""
DARK_NEW = """      page: '#0B101B', card: '#131B2E', line: 'rgba(169,188,214,.22)', ink: '#F8FAFC', sub: '#A9BCD6',
      navy: '#0F172A', navy2: '#131B2E', orange: '#FF5A1F', onOrange: '#0F172A',
      soft: '#131B2E', field: '#131B2E', fieldTx: '#F8FAFC', track: 'rgba(169,188,214,.22)',
      okBg: '#0E2A1C', okTx: '#7BD8A3', errBg: '#131B2E', errTx: '#FF8A80', warnBg: '#131B2E', warnTx: '#FFC9A8'"""

LIGHT_OLD = """      page: '#F5F7FA', card: '#fff', line: '#E7EDF3', ink: '#0A2550', sub: '#7B8799',
      navy: '#0A2550', navy2: '#0A2550', orange: '#FF7B1C', onOrange: '#fff',
      soft: '#FFE7D2', field: '#fff', fieldTx: '#0A2550', track: '#F1F4F7',
      okBg: '#E9F7EF', okTx: '#0B6B3A', errBg: '#FDECEC', errTx: '#8B2E2E', warnBg: '#fff6df', warnTx: '#8d6b29'"""
LIGHT_NEW = """      page: '#F8FAFC', card: '#fff', line: '#E3E9EF', ink: '#0F172A', sub: '#5B6B7C',
      navy: '#0F172A', navy2: '#0F172A', orange: '#FF5A1F', onOrange: '#fff',
      soft: '#FFE1D1', field: '#fff', fieldTx: '#0F172A', track: '#E3E9EF',
      okBg: '#EAF7F0', okTx: '#0B7A46', errBg: '#FDECEC', errTx: '#B4231F', warnBg: '#FFE1D1', warnTx: '#0F172A'"""

t = THEME.read_text(encoding='utf-8')
if DARK_NEW in t and LIGHT_NEW in t:
    print('440: sareeTheme already on the palette')
else:
    if DARK_OLD in t:
        t = t.replace(DARK_OLD, DARK_NEW, 1)
    else:
        print('440: dark skin block not found (already converted)')
    if LIGHT_OLD in t:
        t = t.replace(LIGHT_OLD, LIGHT_NEW, 1)
    else:
        print('440: light skin block not found (already converted)')
    THEME.write_text(t, encoding='utf-8')
    print('440: courier skin now uses the palette (day + night)')

# dialogs and toasts: same palette
PAIRS = [
    ('#0A2550', '#0F172A'),
    ('#FF7B1C', '#FF5A1F'),
    ('#FFE7D2', '#FFE1D1'),
    ('#D24A43', '#B4231F'),
    ('#F5F7FA', '#F8FAFC'),
    ('#E2E8DE', '#E3E9EF'),
    ('#F7F8F5', '#F8FAFC'),
    ('#06193A', '#0B101B'),
]
d = DIALOG.read_text(encoding='utf-8')
before = d
for a, b in PAIRS:
    d = re.sub(re.escape(a), b, d, flags=re.IGNORECASE)
if d != before:
    DIALOG.write_text(d, encoding='utf-8')
    print('440: dialog/toast colours on the palette')
else:
    print('440: dialog/toast already on the palette')


# hard-coded ink inside inline styles goes invisible in dark mode -> use the theme variable
changed = []
for f in sorted(SRC.rglob('*.tsx')):
    t = f.read_text(encoding='utf-8')
    nt = t.replace("color:'#0F172A'", "color:'var(--ink)'").replace('color:"#0F172A"', 'color:"var(--ink)"')
    if nt != t:
        f.write_text(nt, encoding='utf-8')
        changed.append(f.name)
print('440: inline ink colours now read the theme variable %s' % (changed or 'none'))


# status pill: light grey background with theme ink text is invisible in dark

# «أدائي»: الحالة الخضرا والحمرا على توكنات الحالة المعتمدة بس
perf = SRC / 'SareeCaptainPerformance.tsx'
if perf.exists():
    t = perf.read_text(encoding='utf-8')
    nt = t.replace("green: dk ? '#8FE0B0' : '#1E7B4D'", "green: dk ? '#7BD8A3' : '#0B7A46'")
    nt = nt.replace("color: accPct >= goal ? P.green : '#b4231f'", "color: accPct >= goal ? P.green : (dk ? '#FF8A80' : '#B4231F')")
    if nt != t:
        perf.write_text(nt, encoding='utf-8')
        print('440: perf status colours on the approved green/red')
    else:
        print('440: perf status colours already')


# night dividers: no new shade - a low-opacity #A9BCD6 over the surface
DIV = 'rgba(169,188,214,.22)'
for f in (SRC / 'sareeTheme.ts', SRC / 'sareeDialog.ts'):
    if not f.exists():
        continue
    t = f.read_text(encoding='utf-8')
    nt = t.replace('#243049', DIV)
    if nt != t:
        f.write_text(nt, encoding='utf-8')
        print('440: night dividers now a #A9BCD6 tint in %s' % f.name)
css2 = SRC / 'style.css'
c2 = css2.read_text(encoding='utf-8')
n = c2.count('#243049') + c2.count('#243049'.lower())
if n:
    c2 = c2.replace('#243049', DIV).replace('#243049'.lower(), DIV)
    css2.write_text(c2, encoding='utf-8')
    print('440: %d night divider shades -> #A9BCD6 tint' % n)
else:
    print('440: night dividers already a tint')


# شاشات التعريف: «تخطي» في كل شريحة + لون تخطي على توكن الوضع الليلي
intro = SRC / 'SareeAutoLocation.tsx'
if intro.exists():
    t = intro.read_text(encoding='utf-8')
    nt = t.replace("{!last && <button className=\"s3-intro-skip\" onClick={skip}>تخطي</button>}",
                   "{<button className=\"s3-intro-skip\" onClick={skip}>تخطي</button>}")
    if nt != t:
        intro.write_text(nt, encoding='utf-8')
        print('440: intro skip shows on every slide')
    else:
        print('440: intro skip already on every slide')
css3 = SRC / 'style.css'
c3 = css3.read_text(encoding='utf-8')
if '.s3-intro-skip{color:#A9BCD6!important}' not in c3:
    c3 += '\n.s3-intro-skip{color:#A9BCD6!important}\n'
    css3.write_text(c3, encoding='utf-8')
    print('440: intro skip on the night secondary token')
else:
    print('440: intro skip colour already')


# خلفية الجذر: مفيش أبيض يبان تحت المحتوى في أي وضع
th = SRC / 'sareeTheme.ts'
t = th.read_text(encoding='utf-8')
if 's3-night' not in t:
    t = t.replace("""const readDark = () => {
  const v = sareeIsDark();
  if (v === DARK_VALUE) return;""",
"""const syncRoot = (v: boolean) => { try { document.documentElement.classList.toggle('s3-night', v); } catch { /* */ } };
const readDark = () => {
  const v = sareeIsDark();
  syncRoot(v);
  if (v === DARK_VALUE) return;""")
    t = t.replace("""  DARK_VALUE = sareeIsDark();
  if (DARK_TIMER === null)""",
"""  DARK_VALUE = sareeIsDark();
  syncRoot(DARK_VALUE);
  if (DARK_TIMER === null)""")
    th.write_text(t, encoding='utf-8')
    print('440: root night class mirrored on <html>')
else:
    print('440: root night class already')

CSSP = """
/* 440: الوضع الليلي لشاشات المندوب */
.app{--pill-bg:#FFFFFF}
.app.dark{--pill-bg:#131B2E}
.app.dark .s3-mo-tab.on b{background:#0F172A!important;color:#F8FAFC!important}
.app.dark .s3-doc-tx em{color:#FF8A80!important}
html,body,#root{background:#F8FAFC!important}
html.s3-night,html.s3-night body,html.s3-night #root{background:#0B101B!important}
.s3-intro{background-color:#0F172A!important;bottom:calc(-1px - env(safe-area-inset-bottom,0px))!important}
.s3-intro-dots{bottom:calc(150px + env(safe-area-inset-bottom,0px))!important}
#root .s3-intro.is-photo .s3-intro-slide .s3-intro-art{margin:97px auto 0!important;left:0!important;right:0!important;transform:none!important}
#root .s3-intro .s3-intro-art img{left:0!important;right:0!important;margin:0 auto!important;object-position:center center!important}
#root .s3-intro.is-photo .s3-intro-skip{color:#A9BCD6!important}
#root .s3-intro .s3-intro-cta,#root .s3-intro .s3-intro-next{box-shadow:none!important}
#root .s3-intro{background-image:linear-gradient(168deg,#0F172A 0%,rgba(169,188,214,.10) 48%,#0F172A 100%)!important}
#root .app.dark .s3-perf-track{background:rgba(169,188,214,.22)!important}
#root .s3-role-driver .s3-order-chips .s3-mo-tab.on{color:#0F172A!important}
"""
for f in sorted(SRC.rglob('*.tsx')):
    t = f.read_text(encoding='utf-8')
    nt = t.replace("background:'#f1f4f8',color:'var(--ink)'", "background:'var(--pill-bg,#f1f4f8)',color:'var(--ink)'")
    if nt != t:
        f.write_text(nt, encoding='utf-8')
        print('440: status pill now uses the theme background in %s' % f.name)
css = SRC / 'style.css'
c = css.read_text(encoding='utf-8')
if '440: الوضع الليلي لشاشات المندوب' not in c:
    css.write_text(c + CSSP, encoding='utf-8')
    print('440: dark page/badge rules added')
else:
    print('440: dark page/badge rules already')

print('تم: الوضع الليلي لشاشات المندوب على البالِت')

# 440 wired after patch-439 (workflow step fixed)
