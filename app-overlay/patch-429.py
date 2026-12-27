#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
429 — توحيد ألوان أيقونة التطبيق والسبلاش على درجات التطبيق + أيقونة حادة على كل مقاس.

١) أصول البراند (public/brand/sari3-icon.png + اللوك-أب) بتتحوّل ميكانيكيًا:
   الكحلي #042B4E -> #0A2550، البرتقالي #EF8843 -> #FF7B1C،
   والأخضر القديم #0A8F45/#009547 و الأصفر #FFD201 في اللوك-أب -> برتقالي #FF7B1C.
   نفس الرسم بالظبط، مفيش تغيير في الشكل أو النسب.
٢) generate-brand-icons.py: كل مقاس بيتولّد من الأصل ١٠٢٤ برسم على ٤× المقاس
   ثم تنزيل LANCZOS + حدّة معتدلة (UnsharpMask) — مفيش تصغير مباشر من ١٠٢٤ لـ48.
   Idempotent.
"""
import pathlib, sys

ROOT = pathlib.Path('.')
BRAND = ROOT / 'public' / 'brand'
GEN = ROOT / 'app-overlay' / 'generate-brand-icons.py'
MARK = 's3-brand-colors-429'

NAVY_OLD = (0x04, 0x2B, 0x4E)
NAVY_NEW = (0x0A, 0x25, 0x50)
ORANGE_OLD = (0xEF, 0x88, 0x43)
ORANGE_NEW = (0xFF, 0x7B, 0x1C)
WHITE = (0xFF, 0xFF, 0xFF)

HELPER = '''

# %s: تحويل ميكانيكي للألوان على نفس الرسم — الكحلي والبرتقالي لدرجات التطبيق
_NAVY_OLD = (0x04, 0x2B, 0x4E)
_NAVY_NEW = (0x0A, 0x25, 0x50)
_ORANGE_OLD = (0xEF, 0x88, 0x43)
_ORANGE_NEW = (0xFF, 0x7B, 0x1C)
_GREENS = [(0x0A, 0x8F, 0x45), (0x00, 0x95, 0x47), (0x00, 0x95, 0x46), (0x00, 0x94, 0x46),
           (0x00, 0xA3, 0x50), (0x00, 0x9C, 0x4C), (0xFF, 0xD2, 0x01)]


def _dist2(a, b):
    return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2


def recolor_brand(src, dst, greens_to_orange=True):
    """بيحوّل الكحلي/البرتقالي/الأخضر القديم لدرجات التطبيق مع الحفاظ على التدرّج الأصلي."""
    im = Image.open(src).convert("RGBA")
    out = []
    for r, g, b, a in im.get_flattened_data():
        if a == 0:
            out.append((r, g, b, a)); continue
        px = (r, g, b)
        # نسبة الخلط مع الأبيض (بتخلي الحواف ناعمة زي الأصل)
        t = max(0.0, min(1.0, ((r + g + b) / 3.0 - (NAVY_OLD[0] + NAVY_OLD[1] + NAVY_OLD[2]) / 3.0) /
                              (255.0 - (NAVY_OLD[0] + NAVY_OLD[1] + NAVY_OLD[2]) / 3.0)))
        cands = [(_NAVY_OLD, _NAVY_NEW), (_ORANGE_OLD, _ORANGE_NEW)]
        if greens_to_orange:
            cands += [(g0, _ORANGE_NEW) for g0 in _GREENS]
        base, target = min(cands, key=lambda c: _dist2(px, c[0]))
        if _dist2(px, base) > 3 * 60 * 60 and t < 0.55:
            out.append((r, g, b, a)); continue
        # خلط بنفس نسبة الأصل مع الأبيض
        tr = max(0.0, min(1.0, ((r + g + b) / 3.0 - (base[0] + base[1] + base[2]) / 3.0) /
                                (255.0 - (base[0] + base[1] + base[2]) / 3.0)))
        out.append((round(target[0] + (255 - target[0]) * tr),
                    round(target[1] + (255 - target[1]) * tr),
                    round(target[2] + (255 - target[2]) * tr), a))
    im2 = Image.new("RGBA", im.size)
    im2.putdata(out)
    im2.save(dst, format="PNG", optimize=True)
''' % MARK

CRISP = '''

# %s: كل مقاس بيتولّد من الأصل على ٤× ثم ينزل LANCZOS — حواف نضيفة مش تصغير مباشر
def crisp(src, size):
    from PIL import ImageFilter
    big = src.resize((max(size * 4, src.width // 2), max(size * 4, src.width // 2)), Image.Resampling.LANCZOS)
    big = big.filter(ImageFilter.UnsharpMask(radius=1.2, percent=60, threshold=2))
    return big.resize((size, size), Image.Resampling.LANCZOS)
''' % MARK


def patch_generator():
    s = GEN.read_text(encoding='utf-8')
    if MARK in s:
        print('429: generator already patched')
        return
    s = s.replace('def contain(src,size,fraction=1.0):', CRISP.strip() + '\n\n\ndef contain(src,size,fraction=1.0):', 1)
    s = s.replace('save(icon.resize((px,px),Image.Resampling.LANCZOS),res/f"mipmap-{density}/ic_launcher.png")',
                  'save(crisp(icon,px),res/f"mipmap-{density}/ic_launcher.png")', 1)
    GEN.write_text(s, encoding='utf-8')
    print('429: generator -> crisp per-size rendering (4x + LANCZOS + mild unsharp)')


def recolor_assets():
    marker = BRAND / '.colors-429'
    if marker.exists():
        print('429: brand assets already recolored')
        return
    exec(HELPER, globals())
    recolor_brand(BRAND / 'sari3-icon.png', BRAND / 'sari3-icon.png', greens_to_orange=False)
    for name in ('sari3-lockup-white.png', 'sari3-lockup-green.png'):
        p = BRAND / name
        if p.exists():
            recolor_brand(p, p, greens_to_orange=True)
    marker.write_text('429\n', encoding='utf-8')
    print('429: brand assets recolored to #0A2550 / #FF7B1C')


if not (BRAND / 'sari3-icon.png').exists():
    raise SystemExit('429: public/brand/sari3-icon.png missing')

try:
    from PIL import Image  # noqa: F401
except ImportError:
    raise SystemExit('429: Pillow is required (the build installs it before this step)')

recolor_assets()
patch_generator()
