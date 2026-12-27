#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
425 — كارت بانر الرئيسية بنسبة ثابتة 1.68:1 + شارة «إعلان» تحت.

كان ارتفاع الكارت بيتبع محتواه، فالنسبة كانت بتتغير مع عرض الشاشة (1.68 مرة و1.85 مرة)،
والصورة بتتقص من الجنبين أو من فوق وتحت حسب الحالة.
   Idempotent.
"""
import pathlib, sys

ROOT = pathlib.Path('.')
CSS = ROOT / 'src' / 'style.css'
MARK = 's3-hero-ratio-425'


def rd(p):
    return p.read_text(encoding='utf-8')


def wr(p, s):
    p.write_text(s, encoding='utf-8')


def sub(s, old, new, where, count=1):
    if old not in s:
        raise SystemExit('425: anchor missing in %s: %s' % (where, old[:70]))
    return s.replace(old, new, count)


s = rd(CSS)
if MARK in s:
    print('425: already applied')
    sys.exit(0)

# نسبة ثابتة للكارت + المحتوى جواه ياخد الارتفاع كله
s = sub(s, ".saree-hero-carousel{position:relative}",
        ".saree-hero-carousel{position:relative;aspect-ratio:1.68/1} /* %s */" % MARK,
        'css/carousel')

s = sub(s, ".saree-ad-banner>.saree-ad-badge{position:absolute;top:12px;right:12px;z-index:2;",
        ".saree-ad-banner>.saree-ad-badge{position:absolute;top:auto;bottom:12px;right:auto;left:12px;z-index:2; /* %s: الشارة تحت-شمال عشان متغطيش كلام الصورة */" % MARK,
        'css/badge')

# الكارت الافتراضي (بانر التطبيق) لازم يملا الصندوق الثابت
s += ("\n/* %s: كارت الرئيسية بنسبة ثابتة 1.68:1 — البانر الإعلاني والتطبيقي الاتنين بيملوا نفس الصندوق */\n"
      ".saree-hero-carousel>.saree-home-promo{height:100%%;min-height:0!important;margin:0!important}\n"
      ".saree-hero-carousel>.saree-home-promo:not(.saree-ad-banner){box-sizing:border-box}\n"
      ".saree-hero-carousel{overflow:hidden;border-radius:30px}\n"
      ".saree-hero-carousel>.saree-ad-banner{border-radius:0}\n") % MARK

wr(CSS, s)
print('425: hero card fixed at 1.68:1, ad badge moved to the bottom-right')
