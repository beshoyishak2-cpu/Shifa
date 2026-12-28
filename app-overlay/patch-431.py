#!/usr/bin/env python3
"""431: إعلانات كل مكان لوحده، وصورة الإعلان تظهر كاملة من غير أي قص.

1. slotAdFor: مفيش أي fallback — مكان الإعلان لو مفيش إعلان ليه، مفيش بانر خالص.
   صفحة المتجر بتقرا إعلانها هي (placement='store' و merchant_id = المتجر ده).
2. صورة الإعلان بتاخد نسبة الصورة الأصلية بالظبط: الحاوية بتاخد aspect-ratio من
   naturalWidth/naturalHeight وقت التحميل، والصورة بترسم في مسارها (مش absolute/cover).
3. بانر الرئيسية: نسبة الكاروسيل بتتظبط على نسبة صورة الإعلان النشط، وبترجع 1.68
   لما بانر سريع يظهر.
"""
from __future__ import annotations

from pathlib import Path

SRC = Path("src/App.tsx")
CSS = Path("src/style.css")
MARK = "s3-ad-slots-431"

OLD_FOR = (
    "const slotAdFor=(kind:string,excl?:string)=>{const pool=slotAds.filter((a:any)=>a&&a.image_url&&"
    "String(a.merchant_id||'')!==String(excl||''));return pool.find((a:any)=>a.placement===kind)||"
    "pool.find((a:any)=>a.placement==='hero')||pool[0]||null};"
)
NEW_FOR = (
    "/* " + MARK + ": كل مكان بياخد إعلانه هو بس — مفيش fallback لبانر الرئيسية ولا لأي إعلان تاني */\n"
    "const slotAdFor=(kind:string,excl?:string)=>{const pool=slotAds.filter((a:any)=>a&&a.image_url);"
    "if(kind==='store')return pool.find((a:any)=>a.placement==='store'&&String(a.merchant_id||'')===String(excl||''))||null;"
    "return pool.find((a:any)=>a.placement===kind)||null};"
)

OLD_SLOT_IMG = '<img className="saree-ad-slot-img" src={a.image_url} alt="" loading="lazy" decoding="async" onError='
NEW_SLOT_IMG = (
    '<img className="saree-ad-slot-img" src={a.image_url} alt="" loading="lazy" decoding="async" '
    "onLoad={(e:any)=>{const i=e.currentTarget;const box=i&&i.parentElement;"
    "if(box&&i.naturalWidth&&i.naturalHeight)box.style.aspectRatio=i.naturalWidth+' / '+i.naturalHeight}} onError="
)

OLD_HERO_STATE = "const heroSlides=heroAds.filter(adLive)"
NEW_HERO_STATE = (
    "/* " + MARK + ": نسبة الكاروسيل بتتبع نسبة صورة الإعلان النشط */\n"
    "const [heroRatio,setHeroRatio]=useState('1.68 / 1');\n"
    "const heroSlides=heroAds.filter(adLive)"
)

OLD_CAROUSEL = '<div className="saree-hero-carousel" onTouchStart='
NEW_CAROUSEL = '<div className="saree-hero-carousel" style={{aspectRatio:heroNow?heroRatio:\'1.68 / 1\'}} onTouchStart='

OLD_HERO_IMG = '<img className="saree-ad-banner-img" src={heroNow.image_url} alt="" loading="lazy" decoding="async" onError='
NEW_HERO_IMG = (
    '<img className="saree-ad-banner-img" src={heroNow.image_url} alt="" loading="lazy" decoding="async" '
    "onLoad={(e:any)=>{const i=e.currentTarget;if(i.naturalWidth&&i.naturalHeight)setHeroRatio(i.naturalWidth+' / '+i.naturalHeight)}} onError="
)

CSS_BLOCK = """

/* s3-ad-slots-431: صورة الإعلان تظهر كاملة من غير قص في أي مكان */
.saree-ad-slot{aspect-ratio:auto;min-height:0;line-height:0}
.saree-ad-slot-img{position:static;inset:auto;width:100%;height:auto;object-fit:contain;background:#06193A}
.saree-ad-banner-img{object-fit:contain;object-position:center}
"""


def main():
    src = SRC.read_text(encoding="utf-8")
    if MARK in src:
        print("431: App.tsx already patched")
    else:
        for old, new in (
            (OLD_FOR, NEW_FOR),
            (OLD_SLOT_IMG, NEW_SLOT_IMG),
            (OLD_HERO_STATE, NEW_HERO_STATE),
            (OLD_CAROUSEL, NEW_CAROUSEL),
            (OLD_HERO_IMG, NEW_HERO_IMG),
        ):
            if old not in src:
                raise SystemExit("431: anchor missing in App.tsx: %s" % old[:70])
            src = src.replace(old, new, 1)
        SRC.write_text(src, encoding="utf-8")
        print("431: App.tsx -> per-slot ads, no fallback, full-image ratio")

    css = CSS.read_text(encoding="utf-8")
    if MARK in css:
        print("431: style.css already patched")
    else:
        CSS.write_text(css + CSS_BLOCK, encoding="utf-8")
        print("431: style.css -> ad image keeps its own aspect (no crop)")


if __name__ == "__main__":
    main()
