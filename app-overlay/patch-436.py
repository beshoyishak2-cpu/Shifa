#!/usr/bin/env python3
"""436: خلفية الصفحة في النهاري #F8FAFC + بلاطات أيقونات القوائم #FFE1D1 + تعريب شيت اختيار الصورة.

1. خلفية الصفحة (حاوية .app) في الوضع النهاري: #FFFFFF -> #F8FAFC.
   الكروت والهيدر والشريط السفلي والمدخلات تفضل #FFFFFF زي ما هي — مفيش أي استبدال عام للأبيض.
2. بلاطات الأيقونات في القوائم والليستات: #FFEFE8 (اللي كانت #FFE7D2) -> #FFE1D1،
   سواء جاية من var(--soft) أو مكتوبة كدرجة صريحة. بلاطة الخروج الحمرا .out ما اتلمستش.
3. الوضع الليلي ما اتلمسش خالص — كل قاعدة هنا متسكوبة على :not(.dark).
4. شيت اختيار الصورة (الكاميرا/المعرض) كان بيعرض «From Photos / Take Picture» بالإنجليزي:
   البلاوجن بيقرا العناوين من promptLabelHeader/promptLabelPhoto/promptLabelPicture،
   فبنمرّرها عربي في lib/mobile.ts.
"""
from __future__ import annotations

from pathlib import Path

CSS = Path("src/style.css")
MOBILE = Path("lib/mobile.ts")
MARK = "s3-theme-436"

BLOCK = """

/* s3-theme-436: خلفية الصفحة نهاري + بلاطات أيقونات القوائم أغمق شوية (الليلي زي ما هو) */
.app:not(.dark){background:#F8FAFC}
.app:not(.dark) .saree-menu-ico:not(.out),
.app:not(.dark) .saree-info-icon,
.app:not(.dark) .saree-notif-ico,
.app:not(.dark) .saree-rider-week-ic,
.app:not(.dark) .doctor-icon,
.app:not(.dark) .saree-drawer .menu-link svg{background:#FFE1D1}
"""

ANCHOR = "export const isNativeApp = () => Capacitor.isNativePlatform();"

CONST = """/* s3-camera-ar-436: عناوين شيت اختيار الصورة بالعربي بدل From Photos / Take Picture */
const PROMPT_AR = { promptLabelHeader: 'إضافة صورة', promptLabelPhoto: 'من الصور', promptLabelPicture: 'التقاط صورة', promptLabelCancel: 'إلغاء' };
"""

OLD_PROMPT = "source: CameraSource.Prompt"
NEW_PROMPT = "source: CameraSource.Prompt, ...PROMPT_AR"

OLD_OPTS = "const opts: any = { quality: 85,"
NEW_OPTS = "const opts: any = { ...PROMPT_AR, quality: 85,"


def main() -> None:
    css = CSS.read_text(encoding="utf-8")
    if MARK in css:
        print("436: style.css already patched")
    else:
        CSS.write_text(css + BLOCK, encoding="utf-8")
        print("436: page background #F8FAFC + icon tiles #FFE1D1 appended")

    if not MOBILE.exists():
        print("436: lib/mobile.ts not found — camera labels skipped")
        return
    m = MOBILE.read_text(encoding="utf-8")
    if "s3-camera-ar-436" in m:
        print("436: mobile.ts already patched")
        return
    if ANCHOR not in m:
        print("436: mobile.ts anchor missing — camera labels skipped")
        return
    m = m.replace(ANCHOR, CONST + ANCHOR, 1)
    n_prompt = m.count(OLD_PROMPT)
    m = m.replace(OLD_PROMPT, NEW_PROMPT)
    n_opts = m.count(OLD_OPTS)
    m = m.replace(OLD_OPTS, NEW_OPTS)
    MOBILE.write_text(m, encoding="utf-8")
    print("436: camera sheet labels -> Arabic (prompt calls:", n_prompt, ", opts:", n_opts, ")")


if __name__ == "__main__":
    main()
