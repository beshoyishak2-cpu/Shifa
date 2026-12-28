#!/usr/bin/env python3
"""434: توحيد الثيم على درجات التصميم الجديد + تلميع الليلي (بدون أي تغيير في المنطق).

1. استبدال الدرجات القديمة في كل ملفات الستايل:
   #FF7B1C -> #FF5A1F (البرتقالي) · #0A2550 -> #0F172A (الكحلي)
   #F5F7FA -> #F8FAFC (خلفية نهاري) · #06193A -> #0B101B (خلفية ليلي)
   #0A3A5E -> #243049 (حدود ليلي) · #FFE7D2 -> #FFEFE8 (خلفية برتقالي فاتح)
2. خانات الإدخال في «كوبون المتجر» في الليلي: حدود ظاهرة وخلفية مختلفة عن الكارت.
3. بانر «حسابك مقفول لحد التوريد» في الليلي: نسخة داكنة متوازنة بدل الوردي الفاتح.
"""
from __future__ import annotations

from pathlib import Path

CSS = Path("src/style.css")
SRC = Path("src/SareeAds.tsx")
OPS = Path("src/SareeOperationsPanel.tsx")
MARK = "s3-theme-434"

COLOR_MAP = [
    ("#FF7B1C", "#FF5A1F"),
    ("#ff7b1c", "#ff5a1f"),
    ("#0A2550", "#0F172A"),
    ("#0a2550", "#0f172a"),
    ("#F5F7FA", "#F8FAFC"),
    ("#f5f7fa", "#f8fafc"),
    ("#06193A", "#0B101B"),
    ("#06193a", "#0b101b"),
    ("#0A3A5E", "#243049"),
    ("#0a3a5e", "#243049"),
    ("#FFE7D2", "#FFEFE8"),
    ("#ffe7d2", "#ffefe8"),
]

BLOCK = """

/* s3-theme-434: تلميع الليلي بعد توحيد الثيم */
.app.dark .s3-coupon-admin input,.app.dark .s3-coupon-admin textarea,.app.dark .s3-coupon-admin select{background:#131B2E!important;border:1.5px solid #243049!important;color:#F8FAFC!important}
.app.dark .s3-coupon-admin input::placeholder,.app.dark .s3-coupon-admin textarea::placeholder{color:#8FA3B4!important}
.app.dark .s3-coupon-admin input:focus,.app.dark .s3-coupon-admin textarea:focus,.app.dark .s3-coupon-admin select:focus{border-color:#FF5A1F!important;box-shadow:0 0 0 3px rgba(255,90,31,.18)!important}
.app.dark .s3-money-alert{background:#2A1B12!important;border:1.5px solid #5A3A1C!important;color:#FFC9A8!important}
.app.dark .s3-money-alert b,.app.dark .s3-money-alert span{color:#FFC9A8!important}
/* الشريط السفلي في الليلي: غامق بدل الأبيض، مع تباين مقروء */
.app.dark .mobile-bottom-nav.saree-role-nav{background:#0F172A!important;border-color:#0F172A!important;box-shadow:0 -8px 24px rgba(0,0,0,.35)!important}
.app.dark .mobile-bottom-nav.saree-role-nav button{color:#CBD5E1!important}
.app.dark .mobile-bottom-nav.saree-role-nav button.active{color:#FF5A1F!important}
.app.dark .mobile-bottom-nav.saree-role-nav button.active svg{background:#FF5A1F!important;color:#0F172A!important;stroke:#0F172A!important}
.app.dark .mobile-bottom-nav.saree-role-nav button svg{stroke:currentColor!important}
"""

OLD_FAB = "bottom: 'max(88px, calc(env(safe-area-inset-bottom) + 84px))'"
NEW_FAB = "bottom: 'max(150px, calc(env(safe-area-inset-bottom) + 146px))'"


def main():
    css = CSS.read_text(encoding="utf-8")
    if MARK in css:
        print("434: style.css already patched")
        return
    before = css
    counts = {}
    for old, new in COLOR_MAP:
        counts[old] = css.count(old)
        css = css.replace(old, new)
    CSS.write_text(css + BLOCK, encoding="utf-8")
    print("434: colours replaced:", {k: v for k, v in counts.items() if v})
    print("434: dark polish block appended")

    # كل ملفات الـTSX فيها درجات مكتوبة inline — لازم تتحول كمان
    total_files = 0
    for tsx in sorted(Path("src").rglob("*.tsx")):
        txt = tsx.read_text(encoding="utf-8")
        orig = txt
        for old, new in COLOR_MAP:
            if old in txt:
                txt = txt.replace(old, new)
        if txt != orig:
            tsx.write_text(txt, encoding="utf-8")
            total_files += 1
    print("434: inline colour tokens updated in", total_files, "tsx files")

    pad_fix()
    merchant_lock_link()
    merge_money_rows()
    banner_names()
    wording_fix()
    s3c_dark_inputs()
    date_bidi()
    role_nav_padding()
    date_placeholder_hide()
    date_empty_class()
    logo_orange()
    login_padding()
    s3auth_padding()

    if OPS.exists():
        ops = OPS.read_text(encoding="utf-8")
        if OLD_FAB in ops:
            ops = ops.replace(OLD_FAB, NEW_FAB, 1)
            OPS.write_text(ops, encoding="utf-8")
            print("434: admin FAB raised above the bottom nav")
        else:
            print("434: FAB anchor not found (already patched?)")



PAD_MARK = "/* 434-pad: الشريط العايم كان بيغطي آخر سطر في حسابي/طلباتي */"
PAD_BLOCK = PAD_MARK + """
#root .app.customer-nav-enabled{padding-bottom:calc(112px + env(safe-area-inset-bottom,0px))!important}
@media(max-width:700px){#root .app.customer-nav-enabled{padding-bottom:calc(112px + env(safe-area-inset-bottom,0px))!important}}
"""


def pad_fix():
    """434_pad_fix: يرفع الحشو السفلي لشاشات العميل فوق الشريط العايم."""
    css = Path("src/style.css")
    t = css.read_text(encoding="utf-8")
    if PAD_MARK in t:
        print("434: customer bottom padding already patched")
        return
    css.write_text(t.rstrip() + "\n\n" + PAD_BLOCK, encoding="utf-8")
    print("434: customer bottom padding raised to 112px + safe area")



# ===== 434: ربط كارت المتجر بالقفل المالي =====
MONEY_OLD = "    const go = async () => { try { const { data } = await supabase!.rpc('saree_my_money'); if (alive && Array.isArray(data)) setRows(data as MoneyRow[]); } catch { /* old database without SQL 551: show nothing */ } };"
MONEY_NEW = "    const go = async () => { const rows = await fetchMyMoney(); if (alive && rows.length) setRows(rows); };"

CACHE_ANCHOR = "export function useMyMoney() {"
CACHE_ADD = """let myMoneyCache: MoneyRow[] = [];
let myMoneyInflight: Promise<MoneyRow[]> | null = null;
// طلب واحد بس لـsaree_my_money في الجلسة: البانر وكارت المتجر بيشاركوا نفس النتيجة.
async function fetchMyMoney(): Promise<MoneyRow[]> {
  if (!supabase) return [];
  if (myMoneyInflight) return myMoneyInflight;
  myMoneyInflight = (async () => { try { const { data } = await supabase!.rpc('saree_my_money'); const rows = Array.isArray(data) ? (data as MoneyRow[]) : []; myMoneyCache = rows; return rows; } catch { return myMoneyCache; } finally { myMoneyInflight = null; } })();
  return myMoneyInflight;
}
export function useMerchantLock(enabled: boolean): boolean {
  const [locked, setLocked] = useState(false);
  useEffect(() => {
    if (!enabled || !supabase) { setLocked(false); return; }
    let alive = true;
    void fetchMyMoney().then(rows => { if (!alive) return; const r = rows.find(x => x.kind === 'merchant'); setLocked(!!r && moneyState(r) === 'locked'); });
    return () => { alive = false; };
  }, [enabled]);
  return locked;
}

"""

IMPORT_OLD = "import {MerchantDuesBar,MyMoney,StoreInfoCard} from './SareeMoney';"
IMPORT_NEW = "import {MerchantDuesBar,MyMoney,StoreInfoCard,useMerchantLock} from './SareeMoney';"
HOOK_OLD = " const [adminTickets,setAdminTickets]=useState<any[]>([]);"
HOOK_NEW = " const [adminTickets,setAdminTickets]=useState<any[]>([]);\n const merchantLocked=useMerchantLock(role==='merchant');"

SEC_OLD = '<section className="saree-merchant-store">'
SEC_NEW = "<section className={merchantLocked?'saree-merchant-store is-locked':'saree-merchant-store'}>"
SW_OLD = "className={m0.is_open?'saree-switch on':'saree-switch'} disabled={!m0.is_active||actBusy} onClick={()=>void runAct(()=>toggleMerchantStoreOpen(m0))} aria-pressed={!!m0.is_open} aria-label={m0.is_open?'إغلاق المتجر':'فتح المتجر'}"
SW_NEW = "className={(m0.is_open&&!merchantLocked)?'saree-switch on':'saree-switch'} disabled={!m0.is_active||actBusy||merchantLocked} onClick={()=>void runAct(()=>toggleMerchantStoreOpen(m0))} aria-pressed={!!(m0.is_open&&!merchantLocked)} aria-label={merchantLocked?'المتجر مقفول للتوريد':(m0.is_open?'إغلاق المتجر':'فتح المتجر')}"
SM_OLD = "<small>{m0.is_open?'مفتوح · بيستقبل طلبات':'مغلق حالياً'}</small>"
SM_NEW = "<small>{merchantLocked?'مقفول للتوريد':m0.is_open?'مفتوح · بيستقبل طلبات':'مغلق حالياً'}</small>"

LOCK_CSS = """
/* 434-lock: كارت المتجر بيبان مقفول لما الحساب المالي مقفول */
.saree-merchant-store.is-locked{border-color:#E7B4AE}
.saree-merchant-store.is-locked .saree-switch{opacity:.45;cursor:not-allowed}
.saree-merchant-store.is-locked .saree-merchant-store-info small{color:#B3261E;font-weight:700}
.app.dark .saree-merchant-store.is-locked .saree-merchant-store-info small{color:#FF9A8B}
"""


def merchant_lock_link():
    """merchant_lock_link: حالة الكارت والسويتش = مفتوح وأنا مش مقفول ماليًا."""
    money = Path("src/SareeMoney.tsx")
    t = money.read_text(encoding="utf-8")
    if "useMerchantLock" in t:
        print("434: merchant lock already linked")
        return
    if MONEY_OLD not in t or CACHE_ANCHOR not in t:
        print("434: money hook anchor not found — skipped")
        return
    t = t.replace(MONEY_OLD, MONEY_NEW, 1)
    t = t.replace(CACHE_ANCHOR, CACHE_ADD + CACHE_ANCHOR, 1)
    money.write_text(t, encoding="utf-8")

    app = Path("src/App.tsx")
    a = app.read_text(encoding="utf-8")
    for old, new in ((IMPORT_OLD, IMPORT_NEW), (HOOK_OLD, HOOK_NEW), (SEC_OLD, SEC_NEW), (SW_OLD, SW_NEW), (SM_OLD, SM_NEW)):
        if old in a:
            a = a.replace(old, new, 1)
        else:
            print("434: missing anchor ->", old[:60])
    app.write_text(a, encoding="utf-8")

    css = Path("src/style.css")
    c = css.read_text(encoding="utf-8")
    if "434-lock" not in c:
        css.write_text(c.rstrip() + "\n" + LOCK_CSS, encoding="utf-8")
    print("434: merchant store card linked to the money lock")



# ===== 434: بانر واحد لكل حساب + كروت «اشتغل مع سريع» في الوضع الغامق =====
MERGE_ANCHOR = "export function MyMoney({ alertOnly = false, bar = false }"
MERGE_ADD = """// saree_my_money بترجّع صف لكل متجر الحساب عضو فيه، فبانر القفل كان بيتكرر مرة لكل متجر.
// الدمج هنا بيخلي الحساب كله صف واحد: مجموع المستحق + أسماء المتاجر + قفل لو أي متجر مقفول.
export function mergeMoneyRows(rows: MoneyRow[]): MoneyRow[] {
  const out: MoneyRow[] = [];
  const at = new Map<string, number>();
  for (const r of rows) {
    const i = at.get(r.kind);
    if (i == null) { at.set(r.kind, out.length); out.push({ ...r }); continue; }
    const p = out[i];
    const names = [p.name, r.name].filter(Boolean) as string[];
    p.name = [...new Set(names)].join(' · ');
    p.due = Number(p.due || 0) + Number(r.due || 0);
    p.base = Number(p.base || 0) + Number(r.base || 0);
    p.count = Number(p.count || 0) + Number(r.count || 0);
    p.locked = !!(p.locked || r.locked);
    p.reported_at = p.reported_at && r.reported_at ? p.reported_at : null;
    p.pct = null;
  }
  return out;
}

"""
MYMONEY_OLD = "  const { rows, reload } = useMyMoney();"
MYMONEY_NEW = "  const { rows: rawRows, reload } = useMyMoney();\n  const rows = mergeMoneyRows(rawRows);"

WRK_CSS = """
/* 434-wrk: كروت «اشتغل مع سريع» كانت بتفضل بيضاء في الوضع الغامق */
.app.dark .s3wrk-card{background:#0F172A;border:1px solid rgba(248,250,252,.06);box-shadow:0 8px 24px rgba(0,0,0,.35)}
.app.dark .s3wrk-card b{color:#F8FAFC}
.app.dark .s3wrk-card small{color:#A9BCD6}
.app.dark .s3wrk-ico{background:#0B101B}
"""


def merge_money_rows():
    """merge_money_rows: بانر واحد لكل حساب مهما كان عدد المتاجر."""
    f = Path("src/SareeMoney.tsx")
    t = f.read_text(encoding="utf-8")
    if "mergeMoneyRows" in t:
        print("434: money rows already merged")
        return
    if MYMONEY_OLD not in t or MERGE_ANCHOR not in t:
        print("434: MyMoney anchor not found — skipped")
        return
    t = t.replace(MYMONEY_OLD, MYMONEY_NEW, 1)
    t = t.replace(MERGE_ANCHOR, MERGE_ADD + MERGE_ANCHOR, 1)
    f.write_text(t, encoding="utf-8")
    css = Path("src/style.css")
    c = css.read_text(encoding="utf-8")
    if "434-wrk" not in c:
        css.write_text(c.rstrip() + "\n" + WRK_CSS, encoding="utf-8")
    print("434: one money banner per account + dark work cards")



BANNER_OLD = "<b style={{ fontSize: 14, lineHeight: 1.6 }}>🔒 حسابك مقفول لحد التوريد. الميعاد كان الساعة 12 بالليل.</b>"
BANNER_NEW = "<b style={{ fontSize: 14, lineHeight: 1.6 }}>🔒 حسابك مقفول لحد التوريد. الميعاد كان الساعة 12 بالليل.</b>\n    {r.kind === 'merchant' && r.name ? <span style={{ fontSize: 13 }}>المتاجر: <b>{r.name}</b></span> : null}"


def banner_names():
    """banner_names: البانر المجمّع بيسمّي المتاجر مرة واحدة."""
    f = Path("src/SareeMoney.tsx")
    t = f.read_text(encoding="utf-8")
    if "المتاجر: <b>" in t:
        print("434: banner already names the stores")
        return
    if BANNER_OLD not in t:
        print("434: banner anchor not found — skipped")
        return
    f.write_text(t.replace(BANNER_OLD, BANNER_NEW, 1), encoding="utf-8")
    print("434: merged banner names the stores")



WORD_OLD = "🔒 حسابك مقفول لحد التوريد. الميعاد كان الساعة 12 بالليل."
WORD_NEW = "🔒 حسابك مقفول لحد التوريد. آخر ميعاد للتوريد كان 12 بالليل."


def wording_fix():
    """wording_fix: صياغة أوضح لآخر ميعاد توريد."""
    f = Path("src/SareeMoney.tsx")
    t = f.read_text(encoding="utf-8")
    if WORD_NEW in t:
        print("434: banner wording already fixed")
        return
    if WORD_OLD not in t:
        print("434: wording anchor not found — skipped")
        return
    f.write_text(t.replace(WORD_OLD, WORD_NEW, 1), encoding="utf-8")
    print("434: banner wording fixed")



# ===== 434b: خانات الكوبون في الليلي + اتجاه خانات التاريخ + حشو أدوار التشغيل =====
DARK_INPUT_CSS = """
/* 434b-inputs: توحيد الألوان خلّى --line نفس لون الكارت، فخانات الفورم بقت بلا حدود في الليلي */
.app.dark .form-panel input,.app.dark .form-panel select,.app.dark .form-panel textarea,
.app.dark .dialog input,.app.dark .dialog select,.app.dark .dialog textarea,
.app.dark .s3c-form input,.app.dark .s3c-form select,
.app.dark .s3-coupon-admin input,.app.dark .s3-coupon-admin select{
  background:#131C31!important;border:1px solid #243049!important;color:#F8FAFC!important}
.app.dark .form-panel input::placeholder,.app.dark .s3c-form input::placeholder,.app.dark .dialog input::placeholder{color:#8FA3B4!important}
.app.dark input[type="date"],.app.dark input[type="time"],.app.dark input[type="month"],.app.dark input[type="datetime-local"]{color:#F8FAFC!important}
.app.dark input[type="date"]::-webkit-calendar-picker-indicator,
.app.dark input[type="time"]::-webkit-calendar-picker-indicator,
.app.dark input[type="month"]::-webkit-calendar-picker-indicator{filter:invert(1) brightness(1.7);opacity:.9}
"""
BIDI_CSS = """
/* 434b-date: خانات التاريخ كانت بتعرض «يوم/شهر/سنة» معكوسة (bidi) */
input[type="date"],input[type="month"],input[type="time"],input[type="datetime-local"]{direction:rtl;unicode-bidi:plaintext;text-align:right}
input[type="date"]::-webkit-datetime-edit,input[type="month"]::-webkit-datetime-edit,input[type="time"]::-webkit-datetime-edit{unicode-bidi:plaintext;direction:rtl}
input[type="date"]::-webkit-datetime-edit-fields-wrapper{direction:rtl}
"""
PAD_CSS = """
/* 434b-nav: حشو سفلي لكل شاشات التاجر/الأدمن/المندوب فوق الشريط العايم */
#root .app.role-nav-enabled{padding-bottom:calc(112px + env(safe-area-inset-bottom,0px))!important}
@media(max-width:700px){#root .app.role-nav-enabled{padding-bottom:calc(112px + env(safe-area-inset-bottom,0px))!important}}
"""


def _append_css(marker: str, block: str, note: str) -> None:
    css = Path("src/style.css")
    t = css.read_text(encoding="utf-8")
    if marker in t:
        print("434b:", note, "already applied")
        return
    css.write_text(t.rstrip() + "\n" + block, encoding="utf-8")
    print("434b:", note)


def s3c_dark_inputs():
    """s3c_dark_inputs: خانات الفورم ظاهرة في الليلي."""
    _append_css("434b-inputs", DARK_INPUT_CSS, "dark form inputs fixed")


def date_bidi():
    """date_bidi: اتجاه خانات التاريخ في كل الشاشات."""
    _append_css("434b-date", BIDI_CSS, "date fields direction fixed")


def role_nav_padding():
    """role_nav_padding: حشو سفلي لأدوار التشغيل فوق الشريط العايم."""
    _append_css("434b-nav", PAD_CSS, "role screens bottom padding raised")



# ===== 434b2: كروم بيرسم placeholder التاريخ العربي معكوس (باج في كروم نفسه، مش في الستايل) =====
DATE_HIDE_CSS = """
/* 434b2-date: نص placeholder خانة التاريخ العربي بيطلع معكوس في كروم — بنخفيه وبنكتب الصيغة في الليبل */
input[type="date"]:placeholder-shown::-webkit-datetime-edit,
input[type="month"]:placeholder-shown::-webkit-datetime-edit,
input[type="time"]:placeholder-shown::-webkit-datetime-edit{opacity:0}
"""
LABEL_EDITS = [
    ("SareeStoreCoupon.tsx", "<label>تاريخ الانتهاء (اختياري)", "<label>تاريخ الانتهاء — يوم/شهر/سنة (اختياري)"),
    ("SareeFlow.tsx", "<label>تاريخ الانتهاء (اختياري)", "<label>تاريخ الانتهاء — يوم/شهر/سنة (اختياري)"),
    ("SareeAds.tsx", "<label>من تاريخ", "<label>من تاريخ (يوم/شهر/سنة)"),
    ("SareeAds.tsx", "<label>إلى تاريخ (سيبه فاضي لو مفتوح)", "<label>إلى تاريخ (يوم/شهر/سنة) — سيبه فاضي لو مفتوح"),
]


def date_placeholder_hide():
    """date_placeholder_hide: إخفاء placeholder التاريخ المعكوس + الصيغة في الليبل."""
    css = Path("src/style.css")
    t = css.read_text(encoding="utf-8")
    if "434b2-date" in t:
        print("434b2: date placeholder already hidden")
    else:
        css.write_text(t.rstrip() + "\n" + DATE_HIDE_CSS, encoding="utf-8")
        print("434b2: date placeholder hidden")
    for name, old, new in LABEL_EDITS:
        f = Path("src") / name
        if not f.exists():
            continue
        txt = f.read_text(encoding="utf-8")
        if new in txt:
            continue
        if old in txt:
            f.write_text(txt.replace(old, new, 1), encoding="utf-8")
            print("434b2:", name, "label updated")
        else:
            print("434b2:", name, "label anchor not found")



# ===== 434b3: إخفاء نص التاريخ المعكوس عبر كلاس بيتفعّل لما الخانة فاضية =====
DATE_EMPTY_CSS = """
/* 434b3-date: النص العربي الافتراضي لخانة التاريخ بيطلع معكوس في كروم — بنخفيه والخانة فاضية */
.s3-date-empty::-webkit-datetime-edit{opacity:0}
"""
DATE_RE = r'type="date" value=\{([A-Za-z0-9_.]+)\}'
DATE_FILES = ["SareeStoreCoupon.tsx", "SareeFlow.tsx", "SareeAds.tsx", "SareeBadges.tsx"]


def date_empty_class():
    """date_empty_class: كلاس على خانة التاريخ يخفي النص المعكوس لما تكون فاضية."""
    import re
    css = Path("src/style.css")
    c = css.read_text(encoding="utf-8")
    if "434b3-date" in c:
        print("434b3: date empty class css already applied")
    else:
        css.write_text(c.rstrip() + "\n" + DATE_EMPTY_CSS, encoding="utf-8")
        print("434b3: date empty class css added")
    total = 0
    for name in DATE_FILES:
        f = Path("src") / name
        if not f.exists():
            continue
        t = f.read_text(encoding="utf-8")
        if "s3-date-empty" in t:
            continue
        def repl(m):
            v = m.group(1)
            return "type=\"date\" className={%s ? 's3-date' : 's3-date s3-date-empty'} value={%s}" % (v, v)
        new, n = re.subn(DATE_RE, repl, t)
        if n:
            f.write_text(new, encoding="utf-8")
            total += n
            print("434b3:", name, n, "date inputs")
    if total == 0:
        print("434b3: no date inputs matched")



# ===== 434c: صور اللوجو لسه على البرتقالي القديم + هوامش شاشة الدخول =====
OLD_ORANGE = ("#FF7B1C", "#ff7b1c")
NEW_ORANGE = "#FF5A1F"
LOGIN_CSS = """
/* 434c-login: شاشة الدخول كانت بتمس الحواف — نفس هامش باقي الشاشات */
.saree-login-overlay{padding-left:16px;padding-right:16px}
@media(max-width:700px){.saree-login-overlay{padding-left:14px;padding-right:14px}}
"""


def _recolour_png(path):
    """يرجّع عدد البكسلات المتغيرة، أو None لو Pillow مش موجود."""
    try:
        from PIL import Image
    except Exception:
        return None
    im = Image.open(path).convert("RGBA")
    px = im.load()
    w, h = im.size
    tgt = (255, 123, 28)
    changed = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            if abs(r - tgt[0]) < 26 and abs(g - tgt[1]) < 26 and abs(b - tgt[2]) < 26:
                # نفس إزاحة الدرجة (g -33, b +3) على البكسل ونسخه، فالحواف الناعمة تفضل زي ما هي
                ng = g - 33
                nb = b + 3
                px[x, y] = (r, 0 if ng < 0 else ng, 255 if nb > 255 else nb, a)
                changed += 1
    if changed:
        im.save(path)
    return changed


def logo_orange():
    """logo_orange: توحيد البرتقالي في صور اللوجو (SVG + PNG)."""
    changed_files = []
    for svg in sorted(Path("public/brand").glob("*.svg")):
        t = svg.read_text(encoding="utf-8")
        n = t
        for old in OLD_ORANGE:
            n = n.replace(old, NEW_ORANGE)
        if n != t:
            svg.write_text(n, encoding="utf-8")
            changed_files.append(svg.name)
    png_changed = 0
    for png in sorted(Path("public/brand").glob("*.png")):
        res = _recolour_png(png)
        if res is None:
            print("434c: Pillow missing — PNG recolour skipped")
            break
        if res:
            png_changed += 1
    print("434c: svg recoloured", changed_files, "png recoloured", png_changed)


def login_padding():
    """login_padding: هامش أفقي لشاشة الدخول."""
    css = Path("src/style.css")
    t = css.read_text(encoding="utf-8")
    if "434c-login" in t:
        print("434c: login padding already applied")
        return
    css.write_text(t.rstrip() + "\n" + LOGIN_CSS, encoding="utf-8")
    print("434c: login padding applied")



# ===== 434d: الهوامش كانت على كلاس غلط — شاشة الدخول الحقيقية .s3auth =====
AUTH_CSS = """
/* 434d-auth: شاشة الدخول الحقيقية هي .s3auth مش .saree-login — الهوامش هنا */
.overlay.s3auth-overlay{padding-left:16px!important;padding-right:16px!important}
@media(max-width:700px){.overlay.s3auth-overlay{padding-left:14px!important;padding-right:14px!important}}
"""


def s3auth_padding():
    """s3auth_padding: هوامش أفقية لشاشة الدخول الفعلية."""
    css = Path("src/style.css")
    t = css.read_text(encoding="utf-8")
    if "434d-auth" in t:
        print("434d: s3auth padding already applied")
        return
    css.write_text(t.rstrip() + "\n" + AUTH_CSS, encoding="utf-8")
    print("434d: s3auth padding applied")


if __name__ == "__main__":
    main()
