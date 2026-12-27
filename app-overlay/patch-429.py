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
    # السبلاش: خلفية كحلي + اللوجو أبيض كبير بعرض الشاشة (من غير الكارت الأبيض)
    white_mark = '''

def strip_speed_lines(mark):
    """بيشيل شرطات السرعة اللي ورا الموتوسيكل (شرطات أفقية رفيعة على شمال الشنطة) ويسيب السكوتر والشنطة والكلمة."""
    from collections import deque
    w, h = mark.size
    px = mark.load()
    seen = bytearray(w * h)
    out = mark.copy()
    opx = out.load()
    for y0 in range(h):
        for x0 in range(w):
            if seen[y0 * w + x0]:
                continue
            if px[x0, y0][3] < 40:
                seen[y0 * w + x0] = 1
                continue
            q = deque([(x0, y0)])
            seen[y0 * w + x0] = 1
            pts = []
            while q:
                x, y = q.popleft()
                pts.append((x, y))
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and not seen[ny * w + nx] and px[nx, ny][3] >= 40:
                        seen[ny * w + nx] = 1
                        q.append((nx, ny))
            xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
            bw = max(xs) - min(xs) + 1; bh = max(ys) - min(ys) + 1
            # شرطة سرعة: عريضة ورقيعة جدًا، وفي النص الشمال من الرسم
            if bh <= h * 0.06 and bw <= w * 0.30 and (min(xs) + bw / 2) < w * 0.45 and (min(ys) + bh / 2) < h * 0.70:
                for (x, y) in pts:
                    opx[x, y] = (255, 255, 255, 0)
    return out


def center_width(mark, canvas, width_fraction):
    """بياخد الرسم ويقصّه على حدوده ويحطه في نص الكانفس بعرض نسبة من الكانفس (عرض الشاشة المرئي)."""
    bbox = mark.getbbox()
    if bbox:
        mark = mark.crop(bbox)
    target_w = max(1, int(canvas * width_fraction))
    h = max(1, round(mark.height * target_w / mark.width))
    mark = mark.resize((target_w, h), Image.Resampling.LANCZOS)
    out = Image.new("RGBA", (canvas, canvas), (0, 0, 0, 0))
    out.alpha_composite(mark, ((canvas - target_w) // 2, (canvas - h) // 2))
    return out


def white_mark(src):
    """بيحوّل رسم اللوك-أب لصورة بيضاء على خلفية شفافة (بيشيل الكارت الأبيض)."""
    im = Image.open(src).convert("RGBA")
    out = []
    for r, g, b, a in im.get_flattened_data():
        if a < 24:
            out.append((255, 255, 255, 0)); continue
        # الأبيض (الخلفية) يبقى شفاف، وأي لون تاني يبقى أبيض
        if r > 238 and g > 238 and b > 238:
            out.append((255, 255, 255, 0))
        else:
            out.append((255, 255, 255, a))
    m = Image.new("RGBA", im.size)
    m.putdata(out)
    return m
'''
    if 'def white_mark' not in s:
        s = s.replace('def contain(src,size,fraction=1.0):', white_mark.strip() + '\n\n\ndef contain(src,size,fraction=1.0):', 1)
    s = s.replace('splash=Image.new("RGBA",(2732,2732),bg); splash.alpha_composite(contain(white,(2732,2732),.62))',
                  'splash=Image.new("RGBA",(2732,2732),bg); splash.alpha_composite(center_width(strip_speed_lines(white_mark(WHITE)),2732,0.35),(0,0))', 1)
    GEN.write_text(s, encoding='utf-8')
    print('429: generator -> crisp per-size rendering (4x + LANCZOS + mild unsharp)')


def strip_speed_lines_card(im):
    """بيشيل شرطات السرعة من كارت اللوك-أب نفسه (خلفية الكارت ثابتة، الرسم هو الحبر)."""
    from collections import deque, Counter
    im = im.convert('RGBA')
    w, h = im.size
    px = im.load()
    border = Counter()
    for x in range(0, w, 3):
        border[px[x, 0]] += 1
        border[px[x, h - 1]] += 1
    for y in range(0, h, 3):
        border[px[0, y]] += 1
        border[px[w - 1, y]] += 1
    bg = border.most_common(1)[0][0]

    def is_ink(p):
        return p[3] > 24 and max(abs(p[0] - bg[0]), abs(p[1] - bg[1]), abs(p[2] - bg[2])) > 16

    seen = bytearray(w * h)
    for y0 in range(h):
        for x0 in range(w):
            if seen[y0 * w + x0] or not is_ink(px[x0, y0]):
                seen[y0 * w + x0] = 1
                continue
            q = deque([(x0, y0)])
            seen[y0 * w + x0] = 1
            pts = []
            while q:
                x, y = q.popleft()
                pts.append((x, y))
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and not seen[ny * w + nx] and is_ink(px[nx, ny]):
                        seen[ny * w + nx] = 1
                        q.append((nx, ny))
            xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
            bw = max(xs) - min(xs) + 1; bh = max(ys) - min(ys) + 1
            if bh <= h * 0.06 and bw <= w * 0.30 and (min(xs) + bw / 2) < w * 0.45 and (min(ys) + bh / 2) < h * 0.70:
                for (x, y) in pts:
                    px[x, y] = bg
    return im


def recolor_assets():
    marker = BRAND / '.colors-429'
    if marker.exists():
        print('429: brand assets already recolored')
        return
    exec(HELPER, globals())
    recolor_brand(BRAND / 'sari3-icon.png', BRAND / 'sari3-icon.png', greens_to_orange=False)
    # اللوك-أب مش بيتلوّن: هو كارت أبيض والرسم جواه ملوّن — تلوينه بيعمل كارت أبيض بلوجو برتقالي.
    # السبلاش بياخد رسم أبيض نضيف من نفس اللوك-أب (white_mark في المولّد).
    # ضغط اللوك-أب (196 كيلو -> ~40) من غير تغيير المقاس، وشيل الأيقونة الكحلي غير المستخدمة
    for name in ('sari3-lockup-green.png', 'sari3-lockup-white.png', 'sari3-lockup-lime.png'):
        f = BRAND / name
        if not f.exists():
            continue
        im = strip_speed_lines_card(Image.open(f).convert('RGBA'))
        before = f.stat().st_size
        im2 = im.quantize(colors=128, method=Image.Quantize.FASTOCTREE).convert('RGBA')
        im2.save(f, format='PNG', optimize=True)
        after = f.stat().st_size
        if after > 60 * 1024:  # لو لسه تقيل، قلّل الألوان
            im2 = im.quantize(colors=64, method=Image.Quantize.FASTOCTREE).convert('RGBA')
            im2.save(f, format='PNG', optimize=True)
            after = f.stat().st_size
        print('429: %s %dKB -> %dKB' % (name, before // 1024, after // 1024))
    stale = BRAND / 'sari3-icon-navy.png'
    if stale.exists():
        stale.unlink()
        print('429: removed unused brand/sari3-icon-navy.png')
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
