#!/usr/bin/env python3
"""شاشة الإطلاق الأصلية = كحلي سادة #0A2550، من غير أي صورة أو لوجو أو كارت.

بيعدّل حاجات أندرويد المولّدة بس (بعد generate-brand-icons):
  • drawable/splash.png -> كحلي سادة (دي خلفية شاشة الإطلاق على أندرويد أقل من 12)
  • drawable/saree_launch_blank.png -> شفاف 1×1 (أيقونة سبلاش النظام على أندرويد 12+)
  • values/colors.xml -> saree_launch_navy = #0A2550
  • values/styles.xml -> AppTheme.NoActionBarLaunch: خلفية كحلي + أيقونة شفافة
وبيخلّي سبلاش iOS كحلي سادة كمان. السكربت idempotent (بيتشغّل أكتر من مرة بأمان).
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image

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


if __name__ == "__main__":
    main()
