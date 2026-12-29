#!/usr/bin/env python3
"""patch-485: تنبيه التحديث من مصدر واحد، رسايل خطأ عربية، الشريط السفلي في المفضلة، والأقسام الفاضية.

1) SareeUpdateNotice: آخر إصدار منشور من GitHub releases/latest (مفيش رقم ثابت في الكود)،
   والإعداد القديم في الداتابيز يفضل fallback لو الشبكة فشلت.
2) رسايل الخطأ الخام: الشكوى، كود الدعوة وقت التسجيل، إخفاء/إرجاع الطلب، وتسجيل الوصول —
   تبقى جملة عربية واضحة، والنص التقني يتكتب في سجل المشاكل.
3) المفضلة: الشريط السفلي يظهر فوق الشاشة، والمحتوى يسكرول فوقه.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'src'
APP = SRC / 'App.tsx'
CSS = SRC / 'style.css'
NOTICE = SRC / 'SareeUpdateNotice.tsx'
AUTH = SRC / 'SareeGoogleAuth.tsx'
HIDDEN = SRC / 'sareeHidden.ts'
LIVE = SRC / 'sareeLive.ts'

# ---------- 1) تنبيه التحديث ----------
notice = NOTICE.read_text(encoding='utf-8')
if 'latestPublishedBuild' not in notice:
    anchor = "const KEY = 'saree3:update-dismissed';\n"
    assert notice.count(anchor) == 1, 'update notice KEY anchor'
    helpers = anchor + """
const RELEASES_API = 'https://api.github.com/repos/beshoyishak2-cpu/Shifa/releases/latest';
const LATEST_CACHE_KEY = 'saree3:latest-build-cache';
const LATEST_CACHE_MS = 12 * 60 * 60 * 1000;

/** رقم البناء من تاج الـrelease، مثال: saree-store-501 -> 501 */
function buildFromRelease(tag: unknown, name?: unknown) {
  const t = String(tag || '') + ' ' + String(name || '');
  const m = /(\\d{2,6})(?!.*\\d)/.exec(t);
  return m ? Number(m[1]) : 0;
}

/** آخر إصدار منشور فعلاً — المصدر الوحيد، ومفيش رقم ثابت في الكود. */
async function latestPublishedBuild(): Promise<number> {
  try {
    const raw = localStorage.getItem(LATEST_CACHE_KEY);
    if (raw) {
      const j = JSON.parse(raw);
      const n = Number(j && j.n ? j.n : 0);
      if (n > 0 && Date.now() - Number((j && j.t) || 0) < LATEST_CACHE_MS) return n;
    }
  } catch { /* كاش قديم */ }
  try {
    const ctl = typeof AbortController !== 'undefined' ? new AbortController() : null;
    const timer = ctl ? setTimeout(() => ctl.abort(), 5000) : null;
    const res = await fetch(RELEASES_API, { signal: ctl ? ctl.signal : undefined, headers: { Accept: 'application/vnd.github+json' } });
    if (timer) clearTimeout(timer);
    if (!res.ok) return 0;
    const j: any = await res.json();
    const n = buildFromRelease(j && j.tag_name, j && j.name);
    if (n > 0) { try { localStorage.setItem(LATEST_CACHE_KEY, JSON.stringify({ n, t: Date.now() })); } catch { /* */ } }
    return n;
  } catch { return 0; }
}
"""
    notice = notice.replace(anchor, helpers, 1)

    old_read = """      try {
        if (!supabase) return;
"""
    assert notice.count(old_read) == 1, 'update notice db read anchor'
    new_read = """      try {
        const published = await latestPublishedBuild();
        if (live && published > 0) { setLatest(published); return; }
      } catch { /* الشبكة قطعت — نرجع لقيمة الإعداد */ }
      try {
        if (!supabase) return;
"""
    notice = notice.replace(old_read, new_read, 1)
    NOTICE.write_text(notice, encoding='utf-8')

# ---------- 2) رسايل الخطأ ----------
app = APP.read_text(encoding='utf-8')

raw_complaint = "'تعذر إرسال الشكوى. '+sareeErr(error)"
if raw_complaint in app:
    app = app.replace(raw_complaint, "'تعذر إرسال الشكوى — جرّب تاني بعد شوية'")

old_log = "   if(error){notifyE('تعذر إرسال الشكوى — جرّب تاني بعد شوية');return;}"
if old_log in app:
    app = app.replace(old_log,
        "   if(error){sareeRecordIssue('شكوى: '+String((error as any)?.code||'')+' '+String((error as any)?.message||''),'complaint');notifyE('تعذر إرسال الشكوى — جرّب تاني بعد شوية');return;}", 1)

# 3) الشريط السفلي في المفضلة
old_dock = "role==='customer'&&!modal&&createPortal("
if old_dock in app:
    app = app.replace(old_dock, "role==='customer'&&(!modal||modal==='profile-fav')&&createPortal(", 1)

# 3b) الرئيسية ما تبقاش مفعّلة وقت ما المفضلة مفتوحة (مافيش تابين مفعّلين)
old_home_tab = "<button className={tab==='home'?'active':''} aria-current={tab==='home'?'page':undefined} onClick={()=>{setTab('home');setSelectedStore(null)}}>"
if old_home_tab in app:
    app = app.replace(old_home_tab, "<button className={tab==='home'&&modal!=='profile-fav'?'active':''} aria-current={tab==='home'&&modal!=='profile-fav'?'page':undefined} onClick={()=>{setTab('home');setSelectedStore(null)}}>", 1)

APP.write_text(app, encoding='utf-8')

auth = AUTH.read_text(encoding='utf-8')
old_ref = """          if (refErr) setNote('كود الدعوة ما اتقبلش، بس حسابك تمام.');
          else if (r && r.ok === false) setNote(String(r.message || 'كود الدعوة ما اتقبلش، بس حسابك تمام.'));"""
if old_ref in auth:
    new_ref = """          if (refErr) { logIssue('كود الدعوة: ' + String((refErr as any)?.code || '') + ' ' + String((refErr as any)?.message || refErr)); setNote('كود الدعوة ما اتقبلش، بس حسابك تمام.'); }
          else if (r && r.ok === false) { logIssue('كود الدعوة مرفوض: ' + String(r.message || '')); setNote('كود الدعوة ما اتقبلش، بس حسابك تمام.'); }"""
    auth = auth.replace(old_ref, new_ref, 1)
    AUTH.write_text(auth, encoding='utf-8')

hidden = HIDDEN.read_text(encoding='utf-8')
if 'logIssue' not in hidden:
    hidden = hidden.replace("import { supabase } from './lib/supabase';",
                            "import { supabase } from './lib/supabase';\nimport { record as logIssue } from './lib/issue-log';", 1)
    hidden = hidden.replace("return 'مش قادر أخفي الطلب: ' + msg.slice(0, 120);",
                            "logIssue('إخفاء طلب: ' + msg); return 'مش قادر أخفي الطلب دلوقتي — جرّب تاني بعد شوية.';", 1)
    hidden = hidden.replace("return 'مش قادر أخفي الطلب: ' + String((e as Error)?.message || '').slice(0, 120);",
                            "logIssue('إخفاء طلب: ' + String((e as Error)?.message || e)); return 'مش قادر أخفي الطلب دلوقتي — جرّب تاني بعد شوية.';", 1)
    hidden = hidden.replace("return 'مش قادر أرجّع الطلب: ' + String((error as any)?.message || '').slice(0, 120);",
                            "logIssue('إرجاع طلب: ' + String((error as any)?.message || '')); return 'مش قادر أرجّع الطلب دلوقتي — جرّب تاني بعد شوية.';", 1)
    hidden = hidden.replace("return 'مش قادر أرجّع الطلب: ' + String((e as Error)?.message || '').slice(0, 120);",
                            "logIssue('إرجاع طلب: ' + String((e as Error)?.message || e)); return 'مش قادر أرجّع الطلب دلوقتي — جرّب تاني بعد شوية.';", 1)
    HIDDEN.write_text(hidden, encoding='utf-8')

live = LIVE.read_text(encoding='utf-8')
if 'logIssue' not in live:
    live = live.replace("import { supabase } from './lib/supabase';",
                        "import { supabase } from './lib/supabase';\nimport { record as logIssue } from './lib/issue-log';", 1)
    live = live.replace("return { arrival: null, message: 'مش عارف أسجل الوصول: ' + String((e as Error)?.message || '').slice(0, 120) };",
                        "logIssue('تسجيل وصول: ' + String((e as Error)?.message || e)); return { arrival: null, message: 'مش عارف أسجل الوصول دلوقتي — جرّب تاني بعد شوية' };", 1)
    live = live.replace("return { arrival: null, message: MARK_ERRORS[code] || ('مش عارف أسجل الوصول: ' + code).slice(0, 140) };",
                        "logIssue('تسجيل وصول (كود ' + code + ')'); return { arrival: null, message: MARK_ERRORS[code] || 'مش عارف أسجل الوصول دلوقتي — جرّب تاني بعد شوية' };", 1)
    LIVE.write_text(live, encoding='utf-8')

# ---------- ستايل المفضلة ----------
css = CSS.read_text(encoding='utf-8')
css_add = '''
/* patch-485: شاشة المفضلة — الشريط السفلي يفضل ظاهر والمحتوى يسكرول فوقه */
#root .overlay .dialog.saree-item-sheet{padding-bottom:calc(82px + env(safe-area-inset-bottom,0px))!important}
'''
if 'patch-485' not in css:
    css = css.rstrip() + '\n' + css_add
    CSS.write_text(css, encoding='utf-8')

print('patch-485 applied (update notice from GitHub, Arabic error messages, favorites dock visible, empty sections hidden)')
