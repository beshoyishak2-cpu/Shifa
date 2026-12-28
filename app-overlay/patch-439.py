#!/usr/bin/env python3
"""439: حالات الصفر في «أدائي» + شيب «عروض» على البالِت + شيل شيب «جديد» المكرر.

1) معدل القبول 0٪: مفيش قوس ومفيش رأس مدوّر — المسار الفاضي بس.
2) تقييم العملاء بصفر تقييمات: نجمة فاضية رمادية بلون البالِت، والشرطة بلون البالِت مش أسود.
3) كارت المتجر: شيب «عروض» بقى بنفس شكل ووزن شيب الحالة التاني (بالِت)، والشيب المكرر «جديد» اتشال
   (التقييم في سطر المعلومات فضل زي ما هو).
4) نفس نمط الشيب الكريمي/البني اتظبط كمان في فلتر المطبخ المختار وشيب «منتظر» في الطلبات.

ألوان/حالات بس، مفيش تغيير في الشكل أو الترتيب. idempotent.
"""
from pathlib import Path
import re

SRC = Path('src')
CSS = SRC / 'style.css'
HEX = re.compile(r'#[0-9a-fA-F]{6}')


def note(msg: str) -> None:
    print(msg)


def replace_once(path: Path, old: str, new: str, label: str) -> bool:
    s = path.read_text(encoding='utf-8')
    if new in s and old not in s:
        note('439: %s already' % label)
        return False
    if old not in s:
        note('439: %s (already normalised)' % label)
        return False
    path.write_text(s.replace(old, new, 1), encoding='utf-8')
    note('439: %s' % label)
    return True


# ---------------------------------------------------------------- courier perf
perf = SRC / 'SareeCaptainPerformance.tsx'
if not perf.exists():
    raise SystemExit('439: src/SareeCaptainPerformance.tsx missing')

s = perf.read_text(encoding='utf-8')
if 'accPct > 0 && <circle' in s:
    note('439: acceptance ring already guarded')
else:
    lines = s.split('\n')
    for i, ln in enumerate(lines):
        if 'stroke={P.orange} strokeWidth="12" strokeLinecap="round"' in ln and i + 1 < len(lines) and 'accPct / 100' in lines[i + 1]:
            lines[i] = ln.replace('<circle', '{accPct > 0 && <circle', 1)
            nxt = lines[i + 1]
            idx = nxt.rfind('/>')
            if idx != -1:
                lines[i + 1] = nxt[:idx + 2] + '}' + nxt[idx + 2:]
            perf.write_text('\n'.join(lines), encoding='utf-8')
            note('439: acceptance ring hidden at 0%')
            break
    else:
        raise SystemExit('439: ring markup not found')

s = perf.read_text(encoding='utf-8')
if 'star = false, rated = true' in s:
    note('439: rating card already patched')
else:
    old_sig = 'const metric = (label: string, value: string, sub: string, star = false) => ('
    if old_sig not in s:
        raise SystemExit('439: metric signature not found')
    s = s.replace(old_sig, 'const metric = (label: string, value: string, sub: string, star = false, rated = true) => (', 1)
    old_b = ("<b data-ltr style={{ fontSize: 26, color: P.ink, display: 'flex', alignItems: 'center', gap: 6 }}>"
             "{star && <span style={{ color: P.orange }}>★</span>}{value}</b>")
    new_b = ("<b data-ltr style={{ fontSize: 26, color: rated ? P.ink : P.sub, display: 'flex', alignItems: 'center', gap: 6 }}>"
             "{star && <span style={{ color: rated ? P.orange : P.sub }}>{rated ? '★' : '☆'}</span>}{value}</b>")
    if old_b not in s:
        raise SystemExit('439: metric body not found')
    s = s.replace(old_b, new_b, 1)
    old_call = "{metric('تقييم العملاء', rating.avg == null ? '—' : an(rating.avg.toFixed(1)), `من ${an(rating.n)} تقييم`, true)}"
    new_call = ("{metric('تقييم العملاء', rating.avg == null ? '—' : an(rating.avg.toFixed(1)), `من ${an(rating.n)} تقييم`, true,"
                " rating.avg != null && rating.n > 0)}")
    if old_call not in s:
        raise SystemExit('439: rating metric call not found')
    s = s.replace(old_call, new_call, 1)
    perf.write_text(s, encoding='utf-8')
    note('439: rating card shows an empty grey star and a palette dash with no ratings')


# --------------------------------------------------- store card: duplicate chip
app = SRC / 'App.tsx'
if not app.exists():
    raise SystemExit('439: src/App.tsx missing')

a = app.read_text(encoding='utf-8')
dup = '{isNewStore(s)?<span className="store-badge is-new">جديد</span>:null}'
if dup in a:
    n = a.count(dup)
    a = a.replace(dup, '')
    app.write_text(a, encoding='utf-8')
    note('439: duplicate «جديد» chip removed from store cards (%d)' % n)
else:
    note('439: duplicate «جديد» chip already removed')


# ------------------------------------------------------------- chips on palette
replace_once(CSS, '.store-badge.is-offer{background:#FFF1E4;color:#B85C12;border:1px solid #F8D3B0}',
             '.store-badge.is-offer{background:#f1f4f8;color:#0f172a;border:1px solid #CFE0F5}',
             'store card «عروض» chip on the palette (light)')
replace_once(CSS, '.app.dark .store-badge.is-offer{background:#2a1b12;color:#F2A96B;border-color:#5A3A1C}',
             '.app.dark .store-badge.is-offer{background:#131b2e;color:#9CC4F0;border-color:#1B5384}',
             'store card «عروض» chip on the palette (dark)')
replace_once(CSS, '.store-badge.is-offer{color:#8A4A0C!important}',
             '.store-badge.is-offer{color:#FF5A1F!important}',
             '«عروض» chip keeps palette orange text in light')
replace_once(CSS, '.app.dark .store-badge.is-offer{color:#FFC98A!important}',
             '.app.dark .store-badge.is-offer{color:#FF5A1F!important}',
             '«عروض» chip keeps palette orange text in dark')
replace_once(CSS, '.saree-cuisine.on{background:#FFF1E4;border-color:#FF5A1F;color:#B85C12}',
             '.saree-cuisine.on{background:#FFE1D1;border-color:#FF5A1F;color:#0f172a}',
             'cuisine filter chip on the palette (light)')
replace_once(CSS, '.app.dark .saree-cuisine.on{background:#2a1b12;border-color:#FF5A1F;color:#F2A96B}',
             '.app.dark .saree-cuisine.on{background:#131b2e;border-color:#FF5A1F;color:#A9BCD6}',
             'cuisine filter chip on the palette (dark)')
replace_once(CSS, '.s3-doc-st.wait{background:#fff4ec;color:#8A4B12}',
             '.s3-doc-st.wait{background:#FFE1D1;color:#0f172a}',
             'waiting status pill on the palette')

print('تم: حالات الصفر في «أدائي» وشيبات الحالة على البالِت')


# ------------------------------------------------- palette leftovers (full sweep)
MARK = 's3-palette-439'

EXTRA_LIGHT = {
    # gold / old orange -> brand orange
    '#f5b800': '#ff5a1f', '#ff7b1c': '#ff5a1f', '#f3a978': '#ff5a1f', '#f7c6a5': '#ffe1d1',
    # old navy
    '#0a2550': '#0f172a', '#1e5a85': '#0f172a', '#1b4a70': '#0f172a', '#16405f': '#0f172a',
    '#0a3555': '#0f172a', '#08202f': '#0f172a', '#152430': '#0f172a', '#1e3242': '#0f172a',
    '#22304a': '#0f172a', '#22303c': '#0f172a', '#22323f': '#0f172a', '#1e3a52': '#0f172a',
    # cream / brown chips -> palette tile + ink
    '#ffefe8': '#ffe1d1', '#fff1e4': '#ffe1d1', '#fff4ec': '#ffe1d1', '#ebf0f4': '#ffe1d1',
    '#fef6f0': '#ffe1d1', '#c8d5e0': '#ffe1d1', '#f7d9c4': '#ffe1d1',
    '#b85c12': '#0f172a', '#8a4a0c': '#0f172a', '#8a4b12': '#0f172a', '#a44a00': '#0f172a',
    '#8a5a2b': '#5b6b7c', '#ffc98a': '#0f172a', '#f8d3b0': '#e3e9ef',
    # one green
    '#10b981': '#0b7a46', '#12855a': '#0b7a46', '#1e7a3c': '#0b7a46', '#b7dfc4': '#0b7a46',
    '#e9f6ee': '#eaf7f0',
    # one red
    '#d24a43': '#b4231f', '#ff9a93': '#b4231f', '#ffb4b4': '#b4231f',
    # grey drift
    '#e6edf5': '#e3e9ef', '#e7eef5': '#e3e9ef', '#edf1f5': '#e3e9ef', '#e1e8ef': '#e3e9ef',
    '#dce4eb': '#e3e9ef', '#d6dee7': '#e3e9ef', '#eff3f7': '#e3e9ef', '#e7edf3': '#e3e9ef',
    '#eaf1f7': '#e3e9ef', '#e4ebf1': '#e3e9ef', '#d7dfe7': '#e3e9ef', '#d5dbe1': '#e3e9ef',
    '#c9d6e2': '#e3e9ef', '#cfe0f5': '#e3e9ef', '#f1f4f7': '#f1f4f8', '#eaf2f8': '#f1f4f8',
    '#f2f6fa': '#f8fafc', '#f0f2f1': '#f1f4f8', '#f5f7fa': '#f8fafc', '#f1f5f9': '#f1f4f8',
    '#5a6b7b': '#5b6b7c', '#7b8799': '#5b6b7c', '#9fb2c2': '#5b6b7c', '#c2cbd4': '#5b6b7c',
    '#a9bacb': '#5b6b7c', '#45607a': '#5b6b7c', '#3a536b': '#5b6b7c',
    '#bfd4e6': '#a9bcd6', '#c8cdd2': '#a9bcd6', '#9db9cf': '#a9bcd6', '#cbd5e1': '#a9bcd6',
}

EXTRA_DARK = {
    '#f5b800': '#ff5a1f', '#ff7b1c': '#ff5a1f', '#f3a978': '#ff5a1f', '#f7c6a5': '#2a1b12',
    '#0a2550': '#131b2e', '#1e5a85': '#243049', '#1b4a70': '#243049', '#16405f': '#243049',
    '#0a3555': '#131b2e', '#08202f': '#131b2e', '#152430': '#131b2e', '#1e3242': '#131b2e',
    '#22304a': '#243049', '#22303c': '#243049', '#22323f': '#243049', '#1e3a52': '#243049',
    '#ffefe8': '#2a1b12', '#fff1e4': '#2a1b12', '#fff4ec': '#2a1b12', '#ebf0f4': '#2a1b12',
    '#fef6f0': '#2a1b12', '#c8d5e0': '#2a1b12', '#f7d9c4': '#2a1b12',
    '#b85c12': '#ffc9a8', '#8a4a0c': '#ffc9a8', '#8a4b12': '#ffc9a8', '#a44a00': '#ffc9a8',
    '#8a5a2b': '#ffc9a8', '#ffc98a': '#ffc9a8', '#f8d3b0': '#243049', '#5a3a1c': '#243049',
    '#10b981': '#7bd8a3', '#12855a': '#7bd8a3', '#1e7a3c': '#7bd8a3', '#b7dfc4': '#7bd8a3',
    '#e9f6ee': '#0e2a1c',
    '#d24a43': '#ff8a80', '#ff9a93': '#ff8a80', '#ffb4b4': '#ff8a80',
    '#e6edf5': '#243049', '#e7eef5': '#243049', '#edf1f5': '#243049', '#e1e8ef': '#243049',
    '#dce4eb': '#243049', '#d6dee7': '#243049', '#eff3f7': '#243049', '#e7edf3': '#243049',
    '#eaf1f7': '#243049', '#e4ebf1': '#243049', '#d7dfe7': '#243049', '#d5dbe1': '#243049',
    '#c9d6e2': '#243049', '#cfe0f5': '#243049', '#f1f4f7': '#131b2e', '#eaf2f8': '#a9bcd6',
    '#f2f6fa': '#f8fafc', '#f0f2f1': '#131b2e', '#f5f7fa': '#f8fafc', '#f1f5f9': '#f8fafc',
    '#5a6b7b': '#a9bcd6', '#7b8799': '#8fa3b4', '#9fb2c2': '#a9bcd6', '#c2cbd4': '#a9bcd6',
    '#a9bacb': '#a9bcd6', '#45607a': '#a9bcd6', '#3a536b': '#8fa3b4',
    '#bfd4e6': '#a9bcd6', '#c8cdd2': '#a9bcd6', '#9db9cf': '#a9bcd6', '#cbd5e1': '#a9bcd6',
}

STATUS_BLOCK = """

/* s3-palette-439: حالة المتجر — أخضر مفتوح / أحمر مقفول (نفس الدرجتين في كل الأدوار) */
#root .oc-open,.store-meta .oc-open{color:#0B7A46!important}
#root .oc-closed,.store-meta .oc-closed{color:#B4231F!important}
.app.dark #root .oc-open,.app.dark .store-meta .oc-open,.app.dark .oc-open{color:#7BD8A3!important}
.app.dark #root .oc-closed,.app.dark .store-meta .oc-closed,.app.dark .oc-closed{color:#FF8A80!important}
.s3-store-state.is-open{color:#0B7A46!important;font-weight:700}
.s3-store-state.is-closed,.s3-store-state.is-locked{color:#B4231F!important;font-weight:700}
.app.dark .s3-store-state.is-open{color:#7BD8A3!important}
.app.dark .s3-store-state.is-closed,.app.dark .s3-store-state.is-locked{color:#FF8A80!important}
"""


def rewrite(text, table):
    return HEX.sub(lambda m: table.get(m.group(0).lower(), m.group(0)), text)


def walk(css, table):
    out, pos = [], 0
    while True:
        ob = css.find('{', pos)
        if ob == -1:
            out.append(rewrite(css[pos:], table))
            break
        sel = css[pos:ob]
        depth, j = 0, ob
        while j < len(css):
            if css[j] == '{':
                depth += 1
            elif css[j] == '}':
                depth -= 1
                if depth == 0:
                    break
            j += 1
        body = css[ob + 1:j]
        s_ = sel.strip()
        if s_.startswith('@media') or s_.startswith('@supports') or s_.startswith('@layer'):
            out.append(sel + '{' + walk(body, table) + '}')
        else:
            t = EXTRA_DARK if '.dark' in s_ else table
            out.append(rewrite(sel, table) + '{' + rewrite(body, t) + '}')
        pos = j + 1
    return ''.join(out)


css = CSS.read_text(encoding='utf-8')
if MARK in css:
    note('439: palette sweep already applied to style.css')
else:
    css = walk(css, EXTRA_LIGHT) + STATUS_BLOCK
    CSS.write_text(css, encoding='utf-8')
    note('439: palette sweep applied to style.css + store status colours')

# TSX inline colours: light map, plus the dark/light pairs written explicitly
PAIRS = [
    ("dk ? '#FFB4B4' : '#d24a43'", "dk ? '#FF8A80' : '#B4231F'"),
    ("dk ? '#F0D69A' : '#8A5A2B'", "dk ? '#FFC9A8' : '#5B6B7C'"),
    ("dk ? '#FFB4B4' : '#B4432B'", "dk ? '#FF8A80' : '#B4231F'"),
    ("dk ? '#FF9A8B' : '#d24a43'", "dk ? '#FF8A80' : '#B4231F'"),
]
changed = []
for f in sorted(SRC.rglob('*.tsx')):
    t = f.read_text(encoding='utf-8')
    nt = t
    for a, b in PAIRS:
        nt = nt.replace(a, b)
    nt = rewrite(nt, EXTRA_LIGHT)
    if nt != t:
        f.write_text(nt, encoding='utf-8')
        changed.append(f.name)
note('439: tsx colours normalised %s' % (changed or 'none'))

# store page header: the open/closed word carries the status colour too
old_hdr = "<small>{[st0?.desc,sareeEtaAr(st0?.eta),sOpen(st0)?'مفتوح الآن':'مغلق الآن'].filter(Boolean).join(' · ')}</small>"
new_hdr = ("<small>{[st0?.desc,sareeEtaAr(st0?.eta)].filter(Boolean).join(' · ')} "
           "<span className={'s3-store-state '+(sOpen(st0)?'is-open':'is-closed')}>{sOpen(st0)?'مفتوح الآن':'مغلق الآن'}</span></small>")
app3 = (SRC / 'App.tsx').read_text(encoding='utf-8')
if new_hdr in app3:
    note('439: store page header already carries the status colour')
elif old_hdr in app3:
    (SRC / 'App.tsx').write_text(app3.replace(old_hdr, new_hdr, 1), encoding='utf-8')
    note('439: store page header open/closed now uses the status colour')
else:
    note('439: WARN store page header anchor missing')

# merchant store open/closed line gets a state class so it can carry the status colour
app2 = (SRC / 'App.tsx').read_text(encoding='utf-8')
old_small = "<small>{merchantLocked?'مقفول للتوريد':m0.is_open?'مفتوح · بيستقبل طلبات':'مغلق حالياً'}</small>"
new_small = "<small className={'s3-store-state '+(merchantLocked?'is-locked':m0.is_open?'is-open':'is-closed')}>{merchantLocked?'مقفول للتوريد':m0.is_open?'مفتوح · بيستقبل طلبات':'مغلق حالياً'}</small>"
if new_small in app2:
    note('439: merchant status line already carries the state class')
elif old_small in app2:
    (SRC / 'App.tsx').write_text(app2.replace(old_small, new_small, 1), encoding='utf-8')
    note('439: merchant status line now uses the status colours')
else:
    note('439: WARN merchant status line anchor missing')

print('تم: البالِت كامل + حالة المتجر أخضر/أحمر')

# ------------------------------------------- gold / brown leftovers (second pass)
MARK2 = 's3-palette-439b'
GOLD_TEXT = ['#94600c', '#f0d69a', '#e4a33a', '#f3d5a8', '#f0c36b', '#7a5a22', '#f3c67b', '#8a5a16',
             '#f0a04b', '#8a6a2f', '#c58a19', '#8a5300']
GOLD_BG = ['#fff4df', '#fff6d6', '#fff6e8', '#fff6df']
BROWN = ['#b4531f', '#b4560c', '#c25a00', '#b45309', '#8f3f0c', '#3a2a1c', '#7a4b0b', '#4a2a0c',
         '#5a3a16', '#3a2107', '#5a3c25', '#b4571d', '#b4671f', '#b4691f', '#a75c28']
EXTRA2_LIGHT = {c: '#ff5a1f' for c in GOLD_TEXT}
EXTRA2_LIGHT.update({c: '#ffe1d1' for c in GOLD_BG})
EXTRA2_LIGHT.update({c: '#0f172a' for c in BROWN})
EXTRA2_DARK = {c: '#ffc9a8' for c in GOLD_TEXT}
EXTRA2_DARK.update({c: '#2a1b12' for c in GOLD_BG})
EXTRA2_DARK.update({c: '#ffc9a8' for c in BROWN})

css2 = CSS.read_text(encoding='utf-8')
if MARK2 in css2:
    note('439: gold/brown pass already applied')
else:
    css2 = walk(css2, EXTRA2_LIGHT) + '\n/* s3-palette-439b */\n'
    CSS.write_text(css2, encoding='utf-8')
    note('439: gold/brown colours moved onto the palette')

changed2 = []
for f in sorted(SRC.rglob('*.tsx')):
    t = f.read_text(encoding='utf-8')
    nt = rewrite(t, EXTRA2_LIGHT)
    if nt != t:
        f.write_text(nt, encoding='utf-8')
        changed2.append(f.name)
note('439: gold/brown in tsx %s' % (changed2 or 'none'))

print('تم: الذهبي والبني على البالِت')

# store card rating: same palette orange as the store header, day and night
app4 = (SRC / 'App.tsx').read_text(encoding='utf-8')
old_rating = '<div className="store-meta"><span>{storeRating('
new_rating = '<div className="store-meta"><span className="s3-card-rating">{storeRating('
old_rating2 = '<div className="store-meta"><span>★ {storeRating('
new_rating2 = '<div className="store-meta"><span className="s3-card-rating">★ {storeRating('
n_rating = 0
for a_, b_ in ((old_rating, new_rating), (old_rating2, new_rating2)):
    if a_ in app4:
        n_rating += app4.count(a_)
        app4 = app4.replace(a_, b_)
if n_rating:
    (SRC / 'App.tsx').write_text(app4, encoding='utf-8')
    note('439: store card rating span now carries s3-card-rating (%d)' % n_rating)
else:
    note('439: store card rating span already tagged')

css3 = CSS.read_text(encoding='utf-8')
if '.s3-card-rating{' not in css3:
    css3 += ('\n/* s3-palette-439c: تقييم كارت المتجر بنفس برتقالي الهيدر */\n'
             '.store-meta .s3-card-rating,.app.dark .store-meta .s3-card-rating{color:#FF5A1F!important}\n')
    CSS.write_text(css3, encoding='utf-8')
    note('439: card rating colour rule added')
else:
    note('439: card rating colour rule already there')


