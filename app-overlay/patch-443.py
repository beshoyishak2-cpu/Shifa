# -*- coding: utf-8 -*-
"""443: صور شرائح التعريف التلاتة (نسخة بشوي الجاهزة 1320x1320).

- الصور الجاهزة اللي بعتها بشوي (base64 في الريبو) بتتحط زي ما هي.
- الدايرة والقص والظل كله متعمول جوه الصورة، فمفيش object-fit ولا clip ولا transform.
- الصورة بمقاس الصندوق بالظبط، والصندوق 290px عشان الدايرة اللي جوه الصورة (86% منها)
  تطلع 248px — نفس مقاس الدايرة اللي اتوافق عليه.
- الناف بار مخفي على شاشات التعريف والسبلاش.
"""
from pathlib import Path
import base64
import re

ROOT = Path(__file__).resolve().parent.parent
OV = ROOT / 'app-overlay'
AUTO = ROOT / 'src' / 'SareeAutoLocation.tsx'
CSS = ROOT / 'src' / 'style.css'
OUTDIR = ROOT / 'public' / 'intro'
OUTDIR.mkdir(parents=True, exist_ok=True)

for k in ('1', '2', '3'):
    src = OV / ('intro-%s.png.b64' % k)
    if src.exists():
        (OUTDIR / (k + '.png')).write_bytes(base64.b64decode(src.read_text().strip()))
print('443: صور الشرايح التلاتة اتكتبت في public/intro')

src = AUTO.read_text(encoding='utf-8')
src = re.sub(r"'/intro/([123])\.(?:jpg|jpeg|png)'", r"'/intro/\1.png'", src)
src = re.sub(r"<div className=\{'s3-intro-art is-photo[^>]*\}>",
             '<div className="s3-intro-art is-photo is-circle">', src, count=1)
AUTO.write_text(src, encoding='utf-8')
print('443: مسارات الشرايح والكلاس اتظبطوا')

CSS_BLOCK = """
/* ===== 443: الشرايح بصور بشوي الجاهزة 1320x1320 (الدايرة والقص والظل جوه الصورة) ===== */
#root .s3-intro-art.is-circle,
#root .s3-intro .s3-intro-slide .s3-intro-art.is-circle,
#root .s3-intro-art.is-circle.is-bg-white,
#root .s3-intro .s3-intro-slide .s3-intro-art.is-circle.is-bg-white{
  width:min(74vw,290px)!important;max-width:290px!important;height:min(74vw,290px)!important;max-height:290px!important;
  aspect-ratio:1/1!important;min-width:0!important;min-height:0!important;margin:56px auto 0!important;
  border-radius:0!important;background:transparent!important;background-color:transparent!important;
  box-shadow:none!important;overflow:visible!important;display:block!important;padding:0!important}
#root .s3-intro-art.is-circle img,
#root .s3-intro .s3-intro-slide .s3-intro-art.is-circle img,
#root .s3-intro-art.is-circle.is-bg-white img{
  width:100%!important;height:100%!important;max-width:none!important;max-height:none!important;
  min-width:0!important;min-height:0!important;object-fit:fill!important;object-position:center center!important;
  padding:0!important;margin:0!important;display:block!important;border-radius:0!important;
  background:none!important;background-color:transparent!important;filter:none!important;box-shadow:none!important;
  transform:none!important;clip-path:none!important;position:static!important;inset:auto!important}
body:has(.s3-intro) .mobile-bottom-nav:not(.saree-role-nav){display:none!important}
body:has(.saree-splash) .mobile-bottom-nav:not(.saree-role-nav){display:none!important}
"""
css = CSS.read_text(encoding='utf-8')
marker = '/* ===== 443:'
if marker in css:
    css = css[:css.index(marker)]
CSS.write_text(css.rstrip() + '\n' + CSS_BLOCK, encoding='utf-8')
print('443: ستايل الدايرة اتضاف')
