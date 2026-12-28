#!/usr/bin/env python3
"""باتش 431 المجمّع — يحل محل patch-430.py زي ما هو (نفس المسار ونفس أمر التشغيل).

بيعمل حاجتين:
  1) شاشة الإطلاق الأصلية كحلي سادة (نفس شغل 430 بالحرف) — أندرويد و iOS.
  2) نظام التصميم v2 لشاشات الفتح ودور المندوب: CSS مضاف ومحصور + كلاسات الدور
     على الـroot والشريط السفلي + متغيّرات ألوان لخلايا محفظة المندوب.

مفيش أي تغيير في المنطق أو الـAPI أو الجداول. السكربت idempotent:
لو اتشغّل تاني على نفس الكود مش بيكرّر ولا بيبوّظ حاجة.
"""
from __future__ import annotations

import os

#!/usr/bin/env python3
"""شاشة الإطلاق الأصلية = كحلي سادة #0A2550، من غير أي صورة أو لوجو أو كارت.

بيعدّل حاجات أندرويد المولّدة بس (بعد generate-brand-icons):
  • drawable/splash.png -> كحلي سادة (دي خلفية شاشة الإطلاق على أندرويد أقل من 12)
  • drawable/saree_launch_blank.png -> شفاف 1×1 (أيقونة سبلاش النظام على أندرويد 12+)
  • values/colors.xml -> saree_launch_navy = #0A2550
  • values/styles.xml -> AppTheme.NoActionBarLaunch: خلفية كحلي + أيقونة شفافة
وبيخلّي سبلاش iOS كحلي سادة كمان. السكربت idempotent (بيتشغّل أكتر من مرة بأمان).
"""

from pathlib import Path

ROOT = Path.cwd()
AND = ROOT / "android/app/src/main/res"
NAVY = (10, 37, 80)          # #0A2550
NAVY_HEX = "#0A2550"
COLOR_NAME = "saree_launch_navy"
BLANK = "saree_launch_blank"


def save(im, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    im.save(path, format="PNG", optimize=True)


def patch_colors():
    path = AND / "values/colors.xml"
    if path.exists():
        text = path.read_text(encoding="utf-8")
        if COLOR_NAME in text:
            return
        line = '    <color name="%s">%s</color>\n' % (COLOR_NAME, NAVY_HEX)
        text = text.replace("</resources>", line + "</resources>", 1)
        path.write_text(text, encoding="utf-8")
        print("430: colors.xml += %s" % COLOR_NAME)
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <color name="%s">%s</color>\n</resources>\n'
        % (COLOR_NAME, NAVY_HEX),
        encoding="utf-8",
    )
    print("430: colors.xml created with %s" % COLOR_NAME)


def patch_styles():
    path = AND / "values/styles.xml"
    if not path.exists():
        raise SystemExit("430: values/styles.xml missing (run npx cap add android first)")
    text = path.read_text(encoding="utf-8")
    if COLOR_NAME in text:
        print("430: styles.xml already patched")
        return
    anchor = '<style name="AppTheme.NoActionBarLaunch" parent="Theme.SplashScreen">'
    if anchor not in text:
        raise SystemExit("430: AppTheme.NoActionBarLaunch not found in styles.xml")
    extra = (
        anchor
        + '\n        <item name="windowSplashScreenBackground">@color/%s</item>' % COLOR_NAME
        + '\n        <item name="windowSplashScreenAnimatedIcon">@drawable/%s</item>' % BLANK
        + '\n        <item name="windowSplashScreenAnimationDuration">0</item>'
    )
    text = text.replace(anchor, extra, 1)
    path.write_text(text, encoding="utf-8")
    print("430: styles.xml launch theme -> solid navy, blank icon")


def main():
    from PIL import Image  # native part only; the web-only run needs no Pillow
    if not AND.is_dir():
        raise SystemExit("430: android res folder missing")

    save(Image.new("RGB", (2732, 2732), NAVY), AND / "drawable/splash.png")
    save(Image.new("RGBA", (1, 1), (0, 0, 0, 0)), AND / ("drawable/%s.png" % BLANK))
    print("430: splash.png = solid %s (no art), blank splash icon written" % NAVY_HEX)

    patch_colors()
    patch_styles()

    ios = ROOT / "ios/App/App/Assets.xcassets/Splash.imageset/splash.png"
    if ios.parent.is_dir():
        save(Image.new("RGB", (2732, 2732), NAVY), ios)
        print("430: iOS splash = solid navy")

    # تأكيد إن مفيش أي حاجة هتظهر: الملف لازم يكون لون واحد
    im = Image.open(AND / "drawable/splash.png").convert("RGB")
    colors = im.getcolors(maxcolors=8)
    if not colors or len(colors) != 1:
        raise SystemExit("430: splash.png is not a single flat colour: %r" % (colors,))
    print("430: launch screen verified flat %s" % (colors[0][1],))




# ================= patch-431 =================
MARK = '/* ===================== design system v2 (patch-431) ====================='

CSS = r"""/* ===================== design system v2 (patch-431) =====================
   Approved palette (Dec 28): orange #FF5A1F, navy #0F172A, page #F8FAFC,
   dark page #0B101B, dark card #131B2E, green #10B981.
   Scope: opening screens + courier role. Tokens live here so the same set
   can be applied to the other roles later without rework. */
:root{
  --s3-orange:#FF5A1F;--s3-orange-soft:#FFEFE8;--s3-navy:#0F172A;
  --s3-bg:#F8FAFC;--s3-dark:#0B101B;--s3-dark-2:#131B2E;--s3-dark-line:#243049;
  --s3-green:#10B981;--s3-ink:#0F172A;--s3-muted:#64748B;
  --s3-r-card:20px;--s3-r-btn:16px;--s3-sh:0 6px 22px rgba(15,23,42,.06);
}
/* ---------- splash: centred, never clipped ---------- */
.saree-splash{background:var(--s3-navy)!important}
.saree-splash .sp3-group{width:100%;max-width:430px;margin:0 auto;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;padding:0 22px;box-sizing:border-box}
.saree-splash .sp3-mark{width:min(78vw,290px);max-width:100%;height:auto;aspect-ratio:967/825;object-fit:contain;margin:0 auto;display:block}
.saree-splash .sp3-wordmark-wrap{width:min(72vw,290px)!important;max-width:100%;aspect-ratio:800/307;margin:0 auto;display:block}
.saree-splash .sp3-wordmark{display:block;width:100%!important;height:100%!important;object-fit:contain}
.saree-splash-tag{margin:8px 0 0!important;color:#E6ECF5!important;font-size:13px;text-align:center;opacity:1}
.saree-splash-dots{margin-top:12px}
.saree-splash-dots b{background:var(--s3-orange)!important}
/* ---------- first-run intro slides: one rhythm for all three ---------- */
#root .s3-intro.is-photo{background:var(--s3-navy)!important;color:#fff!important;padding:0 24px!important}
#root .s3-intro.is-photo h2{color:#fff!important}
#root .s3-intro.is-photo p{color:#C7D3E3!important}
.s3-intro-skip{left:18px!important;right:auto!important;top:calc(14px + env(safe-area-inset-top,0px))!important;color:#CBD5E1!important;font-size:13px;font-weight:700;padding:8px}
.s3-intro-viewport{width:100%;max-width:420px;display:flex;flex-direction:column;align-items:center;margin:0 auto}
.s3-intro-art.is-photo,.s3-intro-art{width:min(64vw,248px)!important;height:min(64vw,248px)!important;aspect-ratio:1/1;margin-top:96px!important;border-radius:50%!important;overflow:hidden!important;display:grid;place-items:center;background:#fff;box-shadow:0 18px 44px rgba(2,8,20,.35)}
.s3-intro-art.is-photo img,.s3-intro-art img{width:100%!important;height:100%!important;object-fit:cover!important;display:block;border-radius:50%!important}
.s3-intro h2{margin:30px 0 0!important;font-size:25px!important;line-height:1.45;max-width:340px}
.s3-intro p{margin:12px 0 0!important;font-size:13.5px!important;line-height:1.9;max-width:330px;color:#C7D3E3!important}
.s3-intro-dots{bottom:calc(158px + env(safe-area-inset-bottom,0px))!important;left:0;right:0;display:flex;justify-content:center;gap:7px}
.s3-intro-dots i{background:rgba(255,255,255,.3)!important}
.s3-intro-dots i.on{background:var(--s3-orange)!important;width:20px;border-radius:99px}
.s3-intro-cta,.s3-intro-next{left:24px!important;right:24px!important;bottom:calc(40px + env(safe-area-inset-bottom,0px))!important;height:56px;border-radius:18px!important;font-size:15px!important}
.s3-intro-cta{background:var(--s3-orange)!important;color:#fff!important;font-weight:900}
.s3-intro-next{background:transparent!important;border:1.5px solid rgba(255,255,255,.35)!important;color:#fff!important;font-weight:800}
/* ---------- login sheet ---------- */
.s3auth{padding-top:0!important;background:var(--s3-bg)!important;padding-left:0!important;padding-right:0!important}
.s3auth-head{background:var(--s3-navy);margin:0 0 22px!important;padding:calc(30px + env(safe-area-inset-top,0px)) 22px 26px;border-radius:0 0 26px 26px;width:100%;box-sizing:border-box;position:relative}
.s3auth-head h2{color:#fff!important;font-size:24px!important}
.s3auth-sub{color:#C7D3E3!important;font-size:13px!important}
.s3auth-logo{width:92px!important;height:92px!important;margin-bottom:4px!important}
.s3auth-logo-l{display:none!important}
.s3auth-logo-d{display:block!important}
.s3auth-close{top:calc(14px + env(safe-area-inset-top,0px))!important;left:16px!important;border-color:rgba(255,255,255,.22)!important;color:#fff!important;background:rgba(255,255,255,.06)!important;z-index:2}
.s3auth-body,.s3auth-foot{padding:0 22px}
.s3auth .saree-login-field{min-width:0;border-radius:16px!important;border-color:#E2E8F0!important;background:#fff!important}
.s3auth .saree-login-field:focus-within{border-color:var(--s3-orange)!important;box-shadow:0 0 0 3px rgba(255,90,31,.14)!important}
.s3auth .saree-login-pass input{direction:rtl;unicode-bidi:plaintext;text-align:right}
.s3auth .saree-login-prefix{flex:none}
.s3auth .saree-login-pass button{flex:none;color:var(--s3-orange)!important;font-weight:800}
.s3auth .saree-login-submit{border-radius:16px!important;background:var(--s3-orange)!important;color:#fff!important}
.s3auth-forgot{color:var(--s3-orange)!important}
.s3auth-newacct{color:var(--s3-navy)!important}
@media(max-width:360px){
  .s3auth .saree-login-field{padding:0 10px!important}
  .s3auth .saree-login-prefix{padding:7px 8px!important;font-size:12px!important}
  .s3auth .saree-login-pass button{font-size:11px!important;padding:0 4px!important}
  .s3auth .saree-login-field input{font-size:15px!important}
}
/* login — dark mode */
.dark .s3auth{background:var(--s3-dark)!important}
.dark .s3auth-head{background:var(--s3-dark-2)}
.dark .s3auth .saree-login-field{background:var(--s3-dark-2)!important;border-color:var(--s3-dark-line)!important;color:#E6ECF5!important}
.dark .s3auth .saree-login-field input{color:#E6ECF5!important}
.dark .s3auth .saree-login-prefix{background:rgba(255,255,255,.06)!important;color:#E6ECF5!important}
.dark .s3auth .saree-oauth-btn{background:var(--s3-dark-2)!important;border-color:var(--s3-dark-line)!important;color:#E6ECF5!important}
.dark .s3auth-or{color:#93A1B5}
.dark .s3auth-or span{background:var(--s3-dark-line)}
.dark .s3auth-newacct{color:#E6ECF5!important}
.dark .s3auth-terms{color:#93A1B5!important}
/* intro art: perfect circle on all three slides (beats #root .s3-intro.is-photo rules) */
#root .s3-intro.is-photo .s3-intro-art{width:min(64vw,248px)!important;height:min(64vw,248px)!important;max-width:248px!important;margin:96px auto 0!important;border-radius:50%!important;overflow:hidden!important;background:#fff!important;box-shadow:0 18px 44px rgba(2,8,20,.35)!important;display:grid!important;place-items:center!important}
#root .s3-intro.is-photo .s3-intro-art img{width:100%!important;height:100%!important;max-width:100%!important;max-height:100%!important;object-fit:cover!important;padding:0!important;border-radius:50%!important}
#root .s3-intro.is-photo .s3-intro-art{width:248px!important;min-width:0!important;max-width:248px!important;height:248px!important;min-height:0!important;max-height:248px!important;aspect-ratio:1/1!important;border-radius:50%!important;overflow:hidden!important;padding:0!important}
#root .s3-intro.is-photo .s3-intro-art img{width:248px!important;height:248px!important;max-width:248px!important;max-height:248px!important;object-fit:cover!important;padding:0!important;border-radius:50%!important}
/* intro CTA + dots pinned to the viewport (page is taller than the screen) */
#root .s3-intro-dots{position:fixed!important;bottom:calc(108px + env(safe-area-inset-bottom,0px))!important;left:0!important;right:0!important;margin:0!important;z-index:5!important;display:flex!important;justify-content:center!important;gap:7px!important}
#root .s3-intro-cta,#root .s3-intro-next{position:fixed!important;bottom:calc(30px + env(safe-area-inset-bottom,0px))!important;left:24px!important;right:24px!important;width:auto!important;margin:0!important;height:52px!important;display:flex!important;align-items:center!important;justify-content:center!important;z-index:6!important}
/* intro: smaller art so the CTA and dots fit above the safe area */
#root .s3-intro.is-photo .s3-intro-art{width:196px!important;min-width:0!important;max-width:196px!important;height:196px!important;min-height:0!important;max-height:196px!important;margin:44px auto 0!important}
#root .s3-intro.is-photo .s3-intro-art img{width:196px!important;height:196px!important;max-width:196px!important;max-height:196px!important}
#root .s3-intro.is-photo h2{margin:22px 0 0!important;font-size:23px!important}
#root .s3-intro.is-photo p{margin:8px 0 0!important;font-size:13px!important}
#root .s3-intro-dots{position:static!important;margin:18px auto 0!important}
#root .s3-intro-cta,#root .s3-intro-next{position:static!important;margin:20px auto 0!important;height:50px!important;width:calc(100% - 48px)!important;left:auto!important;right:auto!important;bottom:auto!important}
/* intro: place dots + CTA by viewport height (bottom: resolves against a taller page) */
#root .s3-intro .s3-intro-dots{position:absolute!important;top:calc(100dvh - 152px)!important;bottom:auto!important;left:0!important;right:0!important;margin:0!important;display:flex!important;justify-content:center!important;gap:7px!important;z-index:5!important}
#root .s3-intro .s3-intro-cta,#root .s3-intro .s3-intro-next{position:absolute!important;top:calc(100dvh - 100px)!important;bottom:auto!important;left:24px!important;right:24px!important;width:auto!important;margin:0!important;height:52px!important;display:flex!important;align-items:center!important;justify-content:center!important;z-index:6!important}
/* intro: real screen-height column, art takes the free space, dots+CTA pinned above the safe area */
#root .s3-intro.is-photo{display:flex!important;flex-direction:column!important;height:100dvh!important;max-height:100dvh!important;box-sizing:border-box!important;padding:0 22px calc(16px + env(safe-area-inset-bottom,0px))!important;overflow:hidden!important}
#root .s3-intro.is-photo .s3-intro-viewport{flex:1 1 auto!important;min-height:0!important;height:auto!important;width:100%!important;overflow:hidden!important;position:relative!important}
#root .s3-intro.is-photo .s3-intro-slide{display:flex!important;flex-direction:column!important;height:100%!important;width:100%!important;padding:0!important;justify-content:flex-start!important}
#root .s3-intro.is-photo .s3-intro-art{flex:1 1 auto!important;min-height:0!important;max-height:none!important;width:100%!important;height:auto!important;margin:24px 0 0!important;background:transparent!important;box-shadow:none!important;border:0!important;border-radius:0!important;overflow:visible!important;display:flex!important;align-items:center!important;justify-content:center!important;position:relative!important}
#root .s3-intro.is-photo .s3-intro-art img{position:static!important;inset:auto!important;width:min(58vw,190px)!important;height:min(58vw,190px)!important;max-width:190px!important;max-height:190px!important;object-fit:cover!important;padding:0!important;border-radius:50%!important;background:#fff!important;box-shadow:0 18px 44px rgba(2,8,20,.35)!important}
#root .s3-intro.is-photo h2{margin:18px 0 0!important;font-size:23px!important;flex:none!important;text-align:center!important}
#root .s3-intro.is-photo p{margin:8px 0 0!important;font-size:13px!important;flex:none!important;text-align:center!important}
#root .s3-intro.is-photo .s3-intro-dots{position:static!important;left:auto!important;right:auto!important;bottom:auto!important;top:auto!important;margin:0 0 14px!important;flex:none!important;display:flex!important;justify-content:center!important;gap:7px!important;width:100%!important}
#root .s3-intro.is-photo .s3-intro-cta,#root .s3-intro.is-photo .s3-intro-next{position:static!important;left:auto!important;right:auto!important;bottom:auto!important;top:auto!important;margin:0!important;width:100%!important;height:52px!important;flex:none!important;display:flex!important;align-items:center!important;justify-content:center!important;border-radius:18px!important}
#root .s3-intro.is-photo .s3-intro-slide{padding:0 0 18px!important}
#root .s3-intro.is-photo .s3-intro-art img{width:min(54vw,176px)!important;height:min(54vw,176px)!important;max-width:176px!important;max-height:176px!important}
/* intro: art centred in its free space + real gap before the dots */
#root .s3-intro.is-photo .s3-intro-art{flex:1 1 auto!important;min-height:0!important;max-height:calc(100% - 165px)!important;display:flex!important;align-items:center!important;justify-content:center!important;padding:0!important}
#root .s3-intro.is-photo .s3-intro-art img{margin:auto!important;align-self:center!important;position:static!important;inset:auto!important;width:min(54vw,180px)!important;height:min(54vw,180px)!important;max-width:180px!important;max-height:180px!important;object-fit:cover!important;border-radius:50%!important;background:#fff!important;box-shadow:0 18px 44px rgba(2,8,20,.35)!important}
#root .s3-intro.is-photo .s3-intro-slide{padding:0 0 22px!important}
#root .s3-intro.is-photo .s3-intro-slide p{margin:8px 0 0!important;padding-bottom:0!important}
#root .s3-intro.is-photo .s3-intro-dots{margin:18px 0 16px!important;position:static!important}
/* intro art: the container IS the circle (clips every slide, image or bg) and fills more of the space */
#root .s3-intro.is-photo .s3-intro-art{flex:0 0 auto!important;width:min(66vw,240px)!important;min-width:0!important;max-width:240px!important;height:min(66vw,240px)!important;min-height:0!important;max-height:240px!important;aspect-ratio:1/1!important;margin:auto!important;padding:0!important;border-radius:50%!important;overflow:hidden!important;background:#fff!important;box-shadow:0 18px 44px rgba(2,8,20,.35)!important;display:block!important;position:relative!important}
#root .s3-intro.is-photo .s3-intro-art img{position:absolute!important;inset:0!important;width:100%!important;height:100%!important;max-width:none!important;max-height:none!important;object-fit:cover!important;border-radius:50%!important;margin:0!important;padding:0!important}
#root .s3-intro.is-photo h2{margin:0!important}

/* ============ courier (driver) design system v2 — scoped to .s3-role-driver ============ */
.s3-role-driver{--s3-card:#fff;--s3-line:#E6EDF5;--s3-txt:#0F172A;--s3-sub:#5B6B7C}
.app.dark.s3-role-driver{--s3-card:#131B2E;--s3-line:#22304A;--s3-txt:#F1F5F9;--s3-sub:#94A3B8}
.s3-role-driver main{padding-bottom:calc(84px + env(safe-area-inset-bottom,0px))!important}

/* header */
.s3-role-driver .saree-rider-head{background:var(--s3-card)!important;border:1px solid var(--s3-line)!important;border-radius:18px!important;padding:12px 14px!important;display:flex!important;align-items:center!important;gap:10px!important;box-shadow:0 6px 18px rgba(15,23,42,.06)!important;margin:0 0 12px!important}
.s3-role-driver .saree-rider-avatar{width:42px!important;height:42px!important;border-radius:50%!important;background:#0F172A!important;color:#fff!important;display:grid!important;place-items:center!important;font-weight:800!important;font-size:16px!important;order:3!important;margin-inline-start:auto!important}
.s3-role-driver .saree-rider-id{order:1!important;display:flex!important;flex-direction:column!important;gap:2px!important;min-width:0!important}
.s3-role-driver .saree-rider-id b{font-size:15px!important;font-weight:800!important;color:var(--s3-txt)!important}
.s3-role-driver .saree-rider-id small{font-size:11.5px!important;color:var(--s3-sub)!important}
.s3-role-driver .saree-rider-online{order:2!important;margin-inline-start:auto!important;display:flex!important;align-items:center!important}
.s3-role-driver .saree-switch{width:46px!important;height:26px!important;border-radius:99px!important;background:#CBD5E1!important;border:0!important;position:relative!important;transition:background .18s!important}
.s3-role-driver .saree-switch.on{background:#10B981!important}
.s3-role-driver .saree-switch::after{content:"";position:absolute!important;top:3px!important;inset-inline-start:3px!important;width:20px!important;height:20px!important;border-radius:50%!important;background:#fff!important;box-shadow:0 1px 3px rgba(0,0,0,.25)!important;transition:inset-inline-start .18s!important}
.s3-role-driver .saree-switch.on::after{inset-inline-start:23px!important}

/* stat cards */
.s3-role-driver .saree-merchant-stats{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;gap:8px!important;margin:0 0 12px!important}
.s3-role-driver .saree-mstat{background:var(--s3-card)!important;border:1px solid var(--s3-line)!important;border-radius:16px!important;padding:12px 8px!important;display:flex!important;flex-direction:column!important;align-items:center!important;gap:4px!important;box-shadow:0 4px 14px rgba(15,23,42,.05)!important}
.s3-role-driver .saree-mstat b{font-size:19px!important;font-weight:900!important;color:var(--s3-txt)!important;line-height:1.2!important;font-variant-numeric:tabular-nums!important}
.s3-role-driver .saree-mstat b.lime{color:#10B981!important}
.s3-role-driver .saree-mstat small{font-size:10.5px!important;color:var(--s3-sub)!important;text-align:center!important;line-height:1.35!important}

/* offer card */
.s3-role-driver .saree-rider-offer{background:var(--s3-card)!important;border:1px solid var(--s3-line)!important;border-radius:20px!important;padding:14px!important;box-shadow:0 10px 26px rgba(15,23,42,.08)!important;margin:0 0 12px!important}
.s3-role-driver .saree-rider-offer-top{display:flex!important;align-items:center!important;justify-content:space-between!important;gap:8px!important;margin-bottom:10px!important}
.s3-role-driver .saree-rider-offer-top b{font-size:14.5px!important;font-weight:800!important;color:var(--s3-txt)!important}
.s3-role-driver .saree-status-chip{border-radius:99px!important;padding:4px 10px!important;font-size:12px!important;font-weight:800!important;background:rgba(255,90,31,.12)!important;color:#FF5A1F!important;font-variant-numeric:tabular-nums!important}
.s3-role-driver .saree-rider-offer-lines p{margin:0 0 8px!important;font-size:13px!important;color:var(--s3-txt)!important;line-height:1.6!important}
.s3-role-driver .saree-rider-offer-lines p small{display:block!important;font-size:11.5px!important;color:var(--s3-sub)!important}
.s3-role-driver .saree-merchant-order-actions{display:grid!important;grid-template-columns:1fr 1fr!important;gap:8px!important;margin-top:10px!important}
.s3-role-driver .saree-btn{border-radius:14px!important;height:46px!important;font-size:13.5px!important;font-weight:800!important;display:flex!important;align-items:center!important;justify-content:center!important}
.s3-role-driver .saree-btn.lime{background:#10B981!important;color:#fff!important;border:0!important}
.s3-role-driver .saree-btn.ghost{background:transparent!important;color:#0F172A!important;border:1.5px solid #CBD5E1!important}
.app.dark.s3-role-driver .saree-btn.ghost{color:#E2E8F0!important;border-color:#334155!important}

/* quick rows */
.s3-role-driver .saree-rider-week{width:100%!important;background:var(--s3-card)!important;border:1px solid var(--s3-line)!important;border-radius:16px!important;padding:12px 14px!important;display:flex!important;align-items:center!important;gap:12px!important;margin:0 0 10px!important;text-align:start!important;box-shadow:0 4px 14px rgba(15,23,42,.05)!important}
.s3-role-driver .saree-rider-week-ic{width:36px!important;height:36px!important;border-radius:12px!important;background:rgba(255,90,31,.12)!important;color:#FF5A1F!important;display:grid!important;place-items:center!important;flex:none!important}
.s3-role-driver .saree-rider-week-text{display:flex!important;flex-direction:column!important;gap:2px!important;min-width:0!important}
.s3-role-driver .saree-rider-week-text b{font-size:13.5px!important;font-weight:800!important;color:var(--s3-txt)!important}
.s3-role-driver .saree-rider-week-text small{font-size:11px!important;color:var(--s3-sub)!important}

/* panels used by the wallet / performance screens */
.s3-role-driver .panel{background:var(--s3-card)!important;border:1px solid var(--s3-line)!important;border-radius:18px!important;padding:14px!important;box-shadow:0 6px 18px rgba(15,23,42,.05)!important}
.s3-role-driver .panel h2{font-size:15px!important;font-weight:900!important;color:var(--s3-txt)!important;margin:0 0 10px!important}
.s3-role-driver .panel p,.s3-role-driver .panel small{color:var(--s3-sub)!important}
.s3-role-driver .saree-empty-card{background:var(--s3-card)!important;border:1px dashed var(--s3-line)!important;border-radius:16px!important;padding:16px!important;color:var(--s3-sub)!important;font-size:12.5px!important;text-align:center!important}

/* bottom bar — 5 tabs */
.s3-role-driver .mobile-bottom-nav.saree-role-nav{background:var(--s3-card)!important;border-top:1px solid var(--s3-line)!important;box-shadow:0 -6px 20px rgba(15,23,42,.08)!important;padding:6px 6px calc(6px + env(safe-area-inset-bottom,0px))!important;display:grid!important;grid-template-columns:repeat(5,1fr)!important;gap:2px!important}
.s3-role-driver .mobile-bottom-nav.saree-role-nav button{display:flex!important;flex-direction:column!important;align-items:center!important;justify-content:center!important;gap:3px!important;height:52px!important;border-radius:14px!important;background:transparent!important;border:0!important;color:var(--s3-sub)!important;font-size:10.5px!important;font-weight:700!important}
.s3-role-driver .mobile-bottom-nav.saree-role-nav button svg{width:21px!important;height:21px!important}
.s3-role-driver .mobile-bottom-nav.saree-role-nav button.active{background:rgba(255,90,31,.12)!important;color:#FF5A1F!important}
.s3-role-driver .mobile-bottom-nav.saree-role-nav button.active span{font-weight:900!important}

/* bottom bar v2 — portaled to body, so it carries the role class itself */
.mobile-bottom-nav.s3-role-driver{background:#fff!important;border-top:1px solid #E6EDF5!important;box-shadow:0 -6px 20px rgba(15,23,42,.08)!important;padding:6px 6px calc(6px + env(safe-area-inset-bottom,0px))!important;display:grid!important;grid-template-columns:repeat(5,1fr)!important;gap:2px!important}
.mobile-bottom-nav.s3-role-driver.dark{background:#131B2E!important;border-top:1px solid #22304A!important}
.mobile-bottom-nav.s3-role-driver button{display:flex!important;flex-direction:column!important;align-items:center!important;justify-content:center!important;gap:3px!important;height:52px!important;border-radius:14px!important;background:transparent!important;border:0!important;color:#0F172A!important;font-size:10.5px!important;font-weight:700!important;opacity:1!important}
.mobile-bottom-nav.s3-role-driver.dark button{color:#94A3B8!important}
.mobile-bottom-nav.s3-role-driver button svg{width:21px!important;height:21px!important;stroke:#0F172A!important}
.mobile-bottom-nav.s3-role-driver.dark button svg{stroke:#94A3B8!important}
.mobile-bottom-nav.s3-role-driver button.active{background:rgba(255,90,31,.12)!important;color:#FF5A1F!important}
.mobile-bottom-nav.s3-role-driver button.active svg{stroke:#FF5A1F!important}
.mobile-bottom-nav.s3-role-driver button.active span{font-weight:900!important}

/* 431b — header first, availability strip below it, nav labels on one line */
.s3-role-driver .saree-rider{display:flex!important;flex-direction:column!important}
.s3-role-driver .saree-rider-head{order:1!important;width:100%!important;box-sizing:border-box!important}
.s3-role-driver .s3-offline{order:2!important;position:static!important;margin:0 0 12px!important;width:100%!important;box-sizing:border-box!important;display:flex!important;align-items:center!important;justify-content:space-between!important;gap:10px!important;border-radius:16px!important;padding:10px 14px!important;background:rgba(255,90,31,.10)!important;border:1px solid rgba(255,90,31,.28)!important;box-shadow:none!important}
.s3-role-driver .s3-offline b{font-size:13px!important;font-weight:800!important;color:#FF5A1F!important}
.s3-role-driver .s3-offline small{font-size:11px!important;color:var(--s3-sub)!important}
.s3-role-driver .s3-offline button{flex:none!important;border:0!important;border-radius:12px!important;background:#FF5A1F!important;color:#fff!important;font-weight:800!important;font-size:12px!important;padding:9px 14px!important}
.s3-role-driver .saree-merchant-stats{order:3!important}
.s3-role-driver .saree-rider-offer,.s3-role-driver .saree-empty-card{order:4!important}
.s3-role-driver .saree-rider-week{order:5!important}
.mobile-bottom-nav.s3-role-driver button span{white-space:nowrap!important;font-size:9.5px!important;letter-spacing:-0.2px!important;line-height:1.2!important;overflow:visible!important;text-overflow:clip!important}
.mobile-bottom-nav.s3-role-driver button{min-width:0!important;padding:0 2px!important}

/* 431c — nav labels: one line, comfortably inside the tab */
.mobile-bottom-nav.s3-role-driver button span{white-space:nowrap!important;font-size:9px!important;letter-spacing:-0.3px!important;line-height:1.15!important}
.mobile-bottom-nav.s3-role-driver button{padding:0!important}
.mobile-bottom-nav.s3-role-driver{gap:0!important}

/* 431d — fix stacking: header/strip/stats first, everything else keeps DOM order */
.s3-role-driver .saree-rider-head{order:-3!important}
.s3-role-driver .s3-offline{order:-2!important}
.s3-role-driver .saree-merchant-stats{order:-1!important}
.s3-role-driver .saree-rider-offer{order:0!important}
.s3-role-driver .saree-empty-card{order:0!important}
.s3-role-driver .saree-rider-week{order:0!important}

/* 431e — avatar glyph, availability strip contrast, header spacing, phone field guard */
.s3-role-driver .saree-rider-avatar{transform:none!important;direction:rtl!important;unicode-bidi:isolate!important;text-align:center!important;line-height:1!important;margin-inline-start:10px!important}
.s3-role-driver .saree-rider-online{order:2!important;margin-inline-start:auto!important;display:flex!important;align-items:center!important;gap:8px!important}
.s3-role-driver .saree-rider-id{order:1!important;margin-inline-end:auto!important}
/* light mode: strip clearly separated from the cards below */
.s3-role-driver .s3-offline{background:#FFF3ED!important;border:1px solid #FFC9AE!important;box-shadow:0 2px 10px rgba(255,90,31,.08)!important;margin-bottom:14px!important}
.s3-role-driver .s3-offline button{background:#FF5A1F!important;color:#fff!important;box-shadow:0 2px 8px rgba(255,90,31,.35)!important}
/* dark mode: stronger contrast for the strip and its button */
.app.dark.s3-role-driver .s3-offline{background:#1E1420!important;border:1px solid rgba(255,90,31,.55)!important}
.app.dark.s3-role-driver .s3-offline b{color:#FF8A5B!important}
.app.dark.s3-role-driver .s3-offline small{color:#CBB9B2!important}
.app.dark.s3-role-driver .s3-offline button{background:#FF6A33!important;color:#0B101B!important;font-weight:900!important;box-shadow:0 0 0 1px rgba(255,255,255,.25) inset!important}
/* login phone field: keep a guaranteed gap before the +20 badge on narrow screens */
.saree-login-phone input{padding-inline-end:10px!important}
.saree-login-prefix{margin-inline-start:4px!important}

/* 431f — splash loading indicator: continuous motion for the whole loading state, RTL sweep */
.saree-splash-dots i{animation:saree-dot8 1.05s ease-in-out infinite!important}
.saree-splash-dots i:nth-of-type(1){animation-delay:0s!important}
.saree-splash-dots i:nth-of-type(2){animation-delay:.15s!important}
.saree-splash-dots i:nth-of-type(3){animation-delay:.3s!important}
.saree-splash-dots b{animation:saree-pill8 1.4s ease-in-out infinite!important;transform-origin:center!important}
@keyframes saree-dot8{0%,100%{opacity:.35;transform:translateY(0)}50%{opacity:1;transform:translateY(-2px)}}
@keyframes saree-pill8{0%{transform:translateX(0);opacity:.92}50%{transform:translateX(-18px);opacity:1}100%{transform:translateX(0);opacity:.92}}
@media (prefers-reduced-motion:reduce){.saree-splash-dots i,.saree-splash-dots b{animation:none!important}}

/* 431g — courier header avatar: person icon instead of the name initial */
.s3-role-driver .saree-rider-avatar{background:#0F172A!important;color:#fff!important;display:grid!important;place-items:center!important;line-height:0!important;text-align:center!important}
.app.dark.s3-role-driver .saree-rider-avatar{background:#0F172A!important}
.s3-role-driver .saree-rider-avatar svg{width:20px!important;height:20px!important;display:block!important;fill:none!important;stroke:#fff!important;stroke-width:2!important;stroke-linecap:round!important;stroke-linejoin:round!important}

/* 431h — review round 3: avatar icon, active tabs, order-card customer line */
#root .s3-role-driver .saree-rider-avatar{background:#0F172A!important;color:#fff!important}
.s3-role-driver .saree-rider-avatar svg{width:21px!important;height:21px!important;stroke-width:1.9px!important}
/* active tab: same orange in light and dark, solid white label */
#root .s3-role-driver .s3-order-chips .s3-mo-tab.on,
#root .s3-role-driver .s3-order-chips .s3-mo-tab.on{background:#FF5A1F!important;border-color:#FF5A1F!important;color:#fff!important;font-weight:900!important;opacity:1!important}
#root .s3-role-driver .s3-order-chips .s3-mo-tab.on b,
#root .s3-role-driver .s3-order-chips .s3-mo-tab.on b{background:#fff!important;color:#FF5A1F!important;font-weight:900!important}
/* customer name + phone on one line, wraps only when it really must */
.s3-role-driver .cap-cust{flex-direction:row!important;flex-wrap:wrap!important;align-items:baseline!important;gap:2px 8px!important;min-width:0!important}
.s3-role-driver .cap-nums{flex-wrap:wrap!important;gap:2px 10px!important;min-width:0!important}
.s3-role-driver .cap-nums em{white-space:nowrap!important}
.s3-role-driver .cap-line{align-items:center!important}

/* 431i — courier performance: readable dark progress track (orange unchanged) */
#root .app.dark .s3-perf-track{background:#1E4F78!important}
"""


SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'src')


def patch_css_431():
    p = os.path.join(SRC, 'style.css')
    with open(p, encoding='utf-8') as f:
        css = f.read()
    if MARK in css:
        print('css: already applied')
        return
    with open(p, 'a', encoding='utf-8') as f:
        f.write('\n' + CSS + '\n')
    print('css: appended %d chars' % len(CSS))


def patch_intro_text_431():
    p = os.path.join(SRC, 'SareeAutoLocation.tsx')
    if not os.path.exists(p):
        print('intro text: file missing')
        return
    with open(p, encoding='utf-8') as f:
        s = f.read()
    if 'و اكتشف' not in s:
        print('intro text: already fixed')
        return
    s = s.replace('و اكتشف', 'واكتشف')
    with open(p, 'w', encoding='utf-8') as f:
        f.write(s)
    print('intro text: fixed')


def patch_app_431():
    p = os.path.join(SRC, 'App.tsx')
    with open(p, encoding='utf-8') as f:
        s = f.read()
    n = 0

    # 1) role class on the app root (markup only)
    old = "+((restOpen&&!selectedStore)?' rest-on':'')"
    new = "+((restOpen&&!selectedStore)?' rest-on':'')+(' s3-role-'+role)"
    if old in s and "+(' s3-role-'+role)" not in s:
        s = s.replace(old, new, 1)
        n += 1

    # 2) role class on the portaled bottom nav (it lives outside .app)
    o1 = "className={`mobile-bottom-nav saree-role-nav${dark?' dark':''}${role==='merchant'?' s3-bar-even':''}`}"
    n1 = "className={`mobile-bottom-nav saree-role-nav s3-role-${role}${dark?' dark':''}${role==='merchant'?' s3-bar-even':''}`}"
    if o1 in s and n1 not in s:
        s = s.replace(o1, n1, 1)
        n += 1
    o2 = "className={`mobile-bottom-nav saree-role-nav${dark?' dark':''}`} aria-label=\"التنقل الرئيسي\">{navItems.map"
    n2 = "className={`mobile-bottom-nav saree-role-nav s3-role-${role}${dark?' dark':''}`} aria-label=\"التنقل الرئيسي\">{navItems.map"
    if o2 in s and n2 not in s:
        s = s.replace(o2, n2, 1)
        n += 1

    # 3) courier wallet cells: inline colours -> CSS variables (other roles unaffected)
    o3 = "const cell={background:'#F5F7FA',borderRadius:14,padding:'12px 14px'}"
    n3 = "const cell={background:'var(--s3-card,#F5F7FA)',border:'1px solid var(--s3-line,transparent)',borderRadius:14,padding:'12px 14px'}"
    if o3 in s:
        s = s.replace(o3, n3, 1)
        n += 1
    o4 = "const val={margin:'6px 0 0',fontSize:20,fontWeight:800,color:'#064072'}"
    n4 = "const val={margin:'6px 0 0',fontSize:20,fontWeight:800,color:'var(--s3-txt,#064072)'}"
    if o4 in s:
        s = s.replace(o4, n4, 1)
        n += 1

    # 4) driver first tab label: one short word so it never clips
    o5 = "['overview','المهام المتاحة',Truck]"
    n5 = "['overview','المهام',Truck]"
    if o5 in s:
        s = s.replace(o5, n5, 1)
        n += 1

    # 5) courier header avatar: person icon instead of the name initial (visual only)
    o6 = '<span className="saree-avatar saree-rider-avatar">{String(customer.name||' + "'" + 'ك' + "'" + ').trim().charAt(0)}</span>'
    n6 = '<span className="saree-avatar saree-rider-avatar"><UserRound size={20} strokeWidth={2} aria-hidden="true"/></span>'
    if o6 in s:
        s = s.replace(o6, n6, 1)
        n += 1

    # 6) courier performance: class hook on the progress track (dark-mode contrast)
    pf = os.path.join(SRC, 'SareeCaptainPerformance.tsx')
    if os.path.exists(pf):
        with open(pf, encoding='utf-8') as f:
            t = f.read()
        o7 = "<div style={{ height: 10, borderRadius: 999, background: P.track, overflow: " + chr(39) + "hidden" + chr(39) + " }}>"
        n7 = "<div className=" + chr(34) + "s3-perf-track" + chr(34) + " style={{ height: 10, borderRadius: 999, background: P.track, overflow: " + chr(39) + "hidden" + chr(39) + " }}>"
        if o7 in t:
            t = t.replace(o7, n7, 1)
            with open(pf, 'w', encoding='utf-8') as f:
                f.write(t)
            n += 1

    with open(p, 'w', encoding='utf-8') as f:
        f.write(s)
    print('app: %d edits' % n)




def main_431():
    patch_css_431()
    patch_intro_text_431()
    patch_app_431()


if __name__ == "__main__":
    # SAREE_430_WEB_ONLY=1 -> web bundle part only (CSS + role classes). Runs before the build.
    if os.environ.get("SAREE_430_WEB_ONLY") == "1":
        print("430 native part skipped: web-only run")
    elif os.path.isdir(os.path.join(str(ROOT), "android/app/src/main/res")):
        main()
    else:
        print("430 part skipped: android res folder missing")
    main_431()
