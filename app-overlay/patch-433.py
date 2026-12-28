#!/usr/bin/env python3
"""433: مقاس بانر ثابت ٢.٥:١ لصفحة المتجر وصفحات الأقسام + تلميح المقاسات في الفورم + لون القسم النشط في الوضع الليلي.

1. البانر (صفحة المتجر + الأقسام): الحاوية بقت نسبة ثابتة 2.5:1 والصورة بتتغطى (cover)
   جوه الإطار — يعني ارتفاع البانر بقى ١٣٥ نقطة بدل ٢٠١، ومش بيتغير حسب مقاس الصورة المرفوعة.
2. فورم الأدمن: تلميح المقاس بيقول ١٢٠٠×٤٨٠ (٢.٥:١) للأقسام وصفحة المتجر، و١٢٠٠×٧١٤ (١.٦٨:١) للرئيسية.
3. الوضع الليلي: اسم القسم النشط من #F2A96B لـ#FF7B1C — وبس. مفيش أي توحيد ألوان تاني.
"""
from __future__ import annotations

from pathlib import Path

SRC = Path("src/App.tsx")
ADS = Path("src/SareeAds.tsx")
CSS = Path("src/style.css")
MARK = "s3-ad-banner-433"

OLD_SLOT_ONLOAD = (
    "onLoad={(e:any)=>{const i=e.currentTarget;const box=i&&i.parentElement;"
    "if(box&&i.naturalWidth&&i.naturalHeight)box.style.aspectRatio=i.naturalWidth+' / '+i.naturalHeight}} onError="
)
NEW_SLOT_ONLOAD = "onError="

CSS_BLOCK = """

/* s3-ad-banner-433: مقاس بانر ثابت ٢.٥:١ في صفحة المتجر وصفحات الأقسام (١٢٠٠×٤٨٠) */
.saree-ad-slot{aspect-ratio:2.5/1!important;min-height:0}
.saree-ad-slot-img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:center;background:#06193A}
"""

OLD_DARK_CUISINE = ".app.dark .saree-cuisine.on{background:#3A2412;border-color:#FF7B1C;color:#F2A96B}"
NEW_DARK_CUISINE = ".app.dark .saree-cuisine.on{background:#3A2412;border-color:#FF7B1C;color:#FF7B1C}"

OLD_SECTION_HINT = (
    "صفحات الأقسام: بيظهر فوق قائمة المتاجر في صفحة القسم. المقاس المقترح ٢:١ — مثال ١٢٠٠×٦٠٠ بكسل. "
    "التطبيق بيعرض الصورة كاملة بنسبتها، فأي مقاس شغال."
)
NEW_SECTION_HINT = (
    "صفحات الأقسام: بيظهر فوق قائمة المتاجر في صفحة القسم. المقاس ٢.٥:١ — مثال ١٢٠٠×٤٨٠ بكسل. "
    "الإطار ثابت على النسبة دي، فخلي أي كلام مهم في وسط الصورة."
)

OLD_STORE_HINT = (
    "صفحة المتجر: بيظهر جوه صفحة المتجر المختار تحت بيانات المتجر، ومش بيظهر في أي متجر تاني. "
    "المقاس المقترح ٢:١ — مثال ١٢٠٠×٦٠٠ بكسل. التطبيق بيعرض الصورة كاملة بنسبتها."
)
NEW_STORE_HINT = (
    "صفحة المتجر: بيظهر جوه صفحة المتجر المختار تحت بيانات المتجر، ومش بيظهر في أي متجر تاني. "
    "المقاس ٢.٥:١ — مثال ١٢٠٠×٤٨٠ بكسل. الإطار ثابت على النسبة دي، فخلي أي كلام مهم في وسط الصورة."
)

OLD_GENERIC_HINT = "الصورة بتظهر كاملة بنسبتها الأصلية في أي مكان — مفيش قص."
NEW_GENERIC_HINT = "المقاسات: الرئيسية ١.٦٨:١ (١٢٠٠×٧١٤) — الأقسام وصفحة المتجر ٢.٥:١ (١٢٠٠×٤٨٠)."


def main():
    src = SRC.read_text(encoding="utf-8")
    if MARK in src:
        print("433: App.tsx already patched")
    else:
        if OLD_SLOT_ONLOAD not in src:
            raise SystemExit("433: slot image onLoad anchor missing in App.tsx")
        src = src.replace(OLD_SLOT_ONLOAD, NEW_SLOT_ONLOAD, 1)
        SRC.write_text(src, encoding="utf-8")
        print("433: App.tsx -> slot image no longer sets its own aspect ratio (CSS 2.5:1 wins)")

    css = CSS.read_text(encoding="utf-8")
    if MARK in css:
        print("433: style.css already patched")
    else:
        if OLD_DARK_CUISINE not in css:
            raise SystemExit("433: dark cuisine anchor missing in style.css")
        css = css.replace(OLD_DARK_CUISINE, NEW_DARK_CUISINE, 1)
        CSS.write_text(css + CSS_BLOCK, encoding="utf-8")
        print("433: style.css -> banner 2.5:1 + dark active cuisine #FF7B1C")

    ads = ADS.read_text(encoding="utf-8")
    if "٢.٥:١ — مثال ١٢٠٠×٤٨٠" in ads:
        print("433: SareeAds.tsx already patched")
        return
    changed = 0
    for old, new in (
        (OLD_SECTION_HINT, NEW_SECTION_HINT),
        (OLD_STORE_HINT, NEW_STORE_HINT),
        (OLD_GENERIC_HINT, NEW_GENERIC_HINT),
    ):
        if old in ads:
            ads = ads.replace(old, new, 1)
            changed += 1
    if not changed:
        raise SystemExit("433: no hint anchors found in SareeAds.tsx")
    ADS.write_text(ads, encoding="utf-8")
    print("433: SareeAds.tsx -> per-place sizes 1200x480 / 1200x714 (%d hints)" % changed)


if __name__ == "__main__":
    main()
