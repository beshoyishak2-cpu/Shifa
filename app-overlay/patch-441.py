# -*- coding: utf-8 -*-
"""441: الشريط السفلي الجديد للعميل زي المعاينة المعتمدة 7:00 م.

- خلفية كحلي متدرّج #12487E → #071A30، زوايا مستديرة، وظل ناعم تحتها.
- حرف برتقالي #FF5A1F: نسخة من شكل الشريط منزاحة لتحت، باينة خط رفيع تحت.
- فتحة قوس ناعم حوالين التاب الشغال (بروفايل cosine)، مقصوصة عند طرف الشريط.
- دايرة برتقالي نصف قطرها 0.284 من ارتفاع الشريط، مركزها تحت الحد العلوي،
  حواليها هالتين برتقالي شفاف، والأيقونة في نصها بالظبط.
- أيقونات وليبلات بيضاء #F8FAFC، وليبل التاب الشغال زي الباقي تحت الدايرة.
- يشتغل في الفاتح والليلي (الشريط واحد في الاتنين)، وشريط الأدوار زي ما هو.
"""
from pathlib import Path
import math

ROOT = Path(__file__).resolve().parent.parent
APP = ROOT / 'src' / 'App.tsx'
CSS = ROOT / 'src' / 'style.css'

# ---------- مقاسات المعاينة (شريط 1007×190 في الصورة المعتمدة) ----------
BAR_W = 1007.0
BAR_H = 190.0
CORNER = 82.0        # نصف قطر الزاوية
EDGE = 7.0           # إزاحة الحرف البرتقالي
NOTCH_HALF = 150.0   # نص عرض الفتحة
NOTCH_DEPTH = 96.0   # عمق الفتحة
CIRCLE_D = 108.0     # قطر الدايرة
CIRCLE_CY = 15.5     # مركز الدايرة تحت الحد العلوي
EDGE_GAP = 6.0       # مسافة أمان من طرف الشريط


def notch_mask(cx_px: float, half_left: float, half_right: float) -> str:
    """SVG mask (viewBox 0 0 1000 1000، preserveAspectRatio=none)."""
    sx = 1000.0 / BAR_W
    sy = 1000.0 / BAR_H
    rx = CORNER * sx
    ry = CORNER * sy
    cx = cx_px * sx
    hl = half_left * sx
    hr = half_right * sx
    depth = NOTCH_DEPTH * sy

    pts = []
    steps = 30
    for i in range(steps + 1):          # النص الشمال: من half إلى 0
        d = hl * (1 - i / steps)
        y = depth * (1 + math.cos(math.pi * d / hl)) / 2 if hl > 0 else 0
        pts.append((cx - d, y))
    for i in range(1, steps + 1):       # النص اليمين: من 0 إلى half
        d = hr * i / steps
        y = depth * (1 + math.cos(math.pi * d / hr)) / 2 if hr > 0 else 0
        pts.append((cx + d, y))

    def f(v: float) -> str:
        return ('%.2f' % v).rstrip('0').rstrip('.')

    d = []
    d.append('M%s 0' % f(rx))
    d.append('L%s 0' % f(pts[0][0]))
    for (x, y) in pts:
        d.append('L%s %s' % (f(x), f(y)))
    d.append('L%s 0' % f(1000 - rx))
    d.append('A%s %s 0 0 1 1000 %s' % (f(rx), f(ry), f(ry)))
    d.append('L1000 %s' % f(1000 - ry))
    d.append('A%s %s 0 0 1 %s 1000' % (f(rx), f(ry), f(1000 - rx)))
    d.append('L%s 1000' % f(rx))
    d.append('A%s %s 0 0 1 0 %s' % (f(rx), f(ry), f(1000 - ry)))
    d.append('L0 %s' % f(ry))
    d.append('A%s %s 0 0 1 %s 0' % (f(rx), f(ry), f(rx)))
    d.append('Z')
    path = ' '.join(d)
    svg = ("<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1000 1000' "
           "preserveAspectRatio='none'><path d='%s' fill='%%23000'/></svg>" % path)
    enc = (svg.replace('%', '%25').replace('<', '%3C').replace('>', '%3E')
              .replace('#', '%23').replace('"', '%22').replace(' ', '%20'))
    return 'url("data:image/svg+xml,%s")' % enc


def col_centre(index_from_right: int) -> float:
    """مركز العمود (1 = أقصى اليمين) في إحداثيات الشريط."""
    return BAR_W * (1 - (index_from_right - 0.5) / 5.0)


masks = {}
for idx in range(1, 6):
    cx = col_centre(idx)
    hl = min(NOTCH_HALF, cx - EDGE_GAP)
    hr = min(NOTCH_HALF, BAR_W - cx - EDGE_GAP)
    masks[idx] = notch_mask(cx, hl, hr)
flat = notch_mask(BAR_W / 2, NOTCH_HALF, NOTCH_HALF)

rules = []
for idx in range(1, 6):
    rules.append('body .mobile-bottom-nav:not(.saree-role-nav):has(>button:nth-of-type(%d).active){--s3mask:%s}'
                 % (idx, masks[idx]))

CSS_BLOCK = """
/* ===== 441: الشريط السفلي الجديد (معاينة 7:00 م) ===== */
body .mobile-bottom-nav:not(.saree-role-nav){
  --s3w:min(calc(100vw - 16px),560px);
  --s3h:calc(var(--s3w) * 0.18867);
  --s3rx:calc(var(--s3w) * 0.08143);
  --s3mask:%(flat)s;
  position:fixed!important;
  left:50%%!important;right:auto!important;top:auto!important;
  transform:translateX(-50%%)!important;
  bottom:calc(8px + env(safe-area-inset-bottom,0px))!important;
  width:var(--s3w)!important;max-width:none!important;
  height:var(--s3h)!important;min-height:0!important;
  margin:0!important;padding:0!important;
  border:0!important;border-radius:0!important;
  background:transparent!important;
  box-shadow:0 calc(var(--s3h) * 0.06) calc(var(--s3h) * 0.17) rgba(7,26,48,.30)!important;
  display:grid!important;grid-template-columns:repeat(5,minmax(0,1fr))!important;
  align-items:stretch!important;gap:0!important;
  overflow:visible!important;contain:none!important;isolation:isolate;
  direction:rtl;
}
body .mobile-bottom-nav:not(.saree-role-nav)::before,
body .mobile-bottom-nav:not(.saree-role-nav)::after{
  content:'';position:absolute;left:0;right:0;width:100%%;height:100%%;
  border-radius:var(--s3rx);pointer-events:none;
  -webkit-mask-image:var(--s3mask);mask-image:var(--s3mask);
  -webkit-mask-size:100%% 100%%;mask-size:100%% 100%%;
  -webkit-mask-repeat:no-repeat;mask-repeat:no-repeat;
  -webkit-mask-position:0 0;mask-position:0 0;
}
body .mobile-bottom-nav:not(.saree-role-nav)::before{
  top:0;z-index:0;
  background:linear-gradient(180deg,#12487E 0%%,#071A30 100%%);
}
body .mobile-bottom-nav:not(.saree-role-nav)::after{
  top:calc(var(--s3h) * 0.0368);z-index:-1;background:#FF5A1F;
}
%(masks)s
body .mobile-bottom-nav:not(.saree-role-nav) button{
  position:relative!important;z-index:1;
  display:block!important;min-width:0!important;min-height:0!important;
  padding:0!important;margin:0!important;border:0!important;border-radius:0!important;
  background:transparent!important;box-shadow:none!important;
  color:#F8FAFC!important;font:inherit;
  -webkit-tap-highlight-color:transparent;
}
body .mobile-bottom-nav:not(.saree-role-nav) button:before,
body .mobile-bottom-nav:not(.saree-role-nav) button:after{display:none!important}
body .mobile-bottom-nav:not(.saree-role-nav) button>span:last-child{
  position:absolute;left:0;right:0;bottom:calc(var(--s3h) * 0.185);
  text-align:center;font-size:calc(var(--s3h) * 0.166);font-weight:700;line-height:1;
  color:#F8FAFC!important;white-space:nowrap;letter-spacing:0;
}
body .mobile-bottom-nav:not(.saree-role-nav) button .nav-cart-wrap{
  position:static!important;display:block!important;
  width:auto!important;height:auto!important;
  background:none!important;box-shadow:none!important;border-radius:0!important;
  transform:none!important;
}
body .mobile-bottom-nav:not(.saree-role-nav) button .s3-tab-ico{
  position:absolute;left:50%%;top:calc(var(--s3h) * 0.366);
  transform:translate(-50%%,-50%%);
  width:calc(var(--s3h) * 0.36);height:calc(var(--s3h) * 0.36);
  display:grid;place-items:center;border-radius:50%%;
  background:transparent;box-shadow:none;
  transition:top .22s cubic-bezier(.34,1.4,.64,1),width .22s ease,height .22s ease,background-color .2s ease;
}
body .mobile-bottom-nav:not(.saree-role-nav) button .s3-tab-ico::before{
  content:'';position:absolute;left:50%%;top:50%%;transform:translate(-50%%,-50%%);
  width:calc(var(--s3h) * 0.80);height:calc(var(--s3h) * 0.80);border-radius:50%%;
  background:radial-gradient(circle,
     rgba(255,90,31,0) 0 70.8%%,
     rgba(255,90,31,.15) 70.8%% 85.4%%,
     rgba(255,90,31,.09) 85.4%% 100%%,
     rgba(255,90,31,0) 100%%);
  z-index:-1;pointer-events:none;opacity:0;transition:opacity .2s ease;
}
body .mobile-bottom-nav:not(.saree-role-nav) button .s3-tab-ico svg{
  width:calc(var(--s3h) * 0.36)!important;height:calc(var(--s3h) * 0.36)!important;
  background:none!important;border-radius:0!important;box-shadow:none!important;padding:0!important;
  stroke:#F8FAFC!important;stroke-width:1.8;position:relative;z-index:1;
}
body .mobile-bottom-nav:not(.saree-role-nav) button.active .s3-tab-ico{
  top:calc(var(--s3h) * -0.0053)!important;
  width:calc(var(--s3h) * 0.6947)!important;height:calc(var(--s3h) * 0.6947)!important;
  background:#FF5A1F!important;box-shadow:none!important;border-radius:50%%!important;
}
body .mobile-bottom-nav:not(.saree-role-nav) button.active .s3-tab-ico::before{opacity:1}
body .mobile-bottom-nav:not(.saree-role-nav) button.active .s3-tab-ico svg{
  width:calc(var(--s3h) * 0.506)!important;height:calc(var(--s3h) * 0.506)!important;
  background:none!important;border-radius:0!important;box-shadow:none!important;padding:0!important;
  stroke:#fff!important;stroke-width:1.9;transform:none!important;
}
html body .mobile-bottom-nav:not(.saree-role-nav){
  background:transparent!important;background-color:transparent!important;
}
body .mobile-bottom-nav:not(.saree-role-nav) button .nav-cart-badge{
  top:calc(var(--s3h) * 0.03);right:calc(50%% - var(--s3h) * 0.30);
  left:auto;bottom:auto;
  width:calc(var(--s3h) * 0.20);min-width:0;height:calc(var(--s3h) * 0.20);
  padding:0;border-radius:50%%;background:#FF5A1F;color:#0F172A;
  font-size:calc(var(--s3h) * 0.11);font-style:normal;font-weight:800;line-height:1;
  display:grid;place-items:center;border:calc(var(--s3h) * 0.012) solid #0B1B2E;
}
body .mobile-bottom-nav:not(.saree-role-nav) button.active .nav-cart-badge{
  top:calc(var(--s3h) * -0.06);right:calc(50%% - var(--s3h) * 0.34);border-color:#fff;
}
#root .app.customer-nav-enabled{
  padding-bottom:calc((100vw - 16px) * 0.2284 + 24px)!important;
}
@media(prefers-reduced-motion:reduce){
  body .mobile-bottom-nav:not(.saree-role-nav) button .s3-tab-ico{transition:none!important}
}
""" % {'masks': '\n'.join(rules), 'flat': flat}

tsx = APP.read_text(encoding='utf-8')
if 's3-tab-ico' not in tsx:
    for icon in ('Home', 'Search', 'ShoppingCart', 'ClipboardList', 'UserRound'):
        old = '<%s size={20}/>' % icon
        new = '<span className="s3-tab-ico"><%s size={20}/></span>' % icon
        if tsx.count(old) != 1:
            raise SystemExit('unexpected %s count in App.tsx: %d' % (icon, tsx.count(old)))
        tsx = tsx.replace(old, new)
    APP.write_text(tsx, encoding='utf-8')
    print('441: أيقونات الشريط اتغلفت في s3-tab-ico')
else:
    print('441: الأيقونات متغلفة قبل كده')

css = CSS.read_text(encoding='utf-8')
marker = '/* ===== 441:'
if marker in css:
    css = css[:css.index(marker)]
css = css.rstrip() + '\n' + CSS_BLOCK
CSS.write_text(css, encoding='utf-8')
print('441: ستايل الشريط الجديد اتضاف')
