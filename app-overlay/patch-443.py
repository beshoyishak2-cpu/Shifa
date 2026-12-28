# -*- coding: utf-8 -*-
"""443: صور شرائح التعريف التلاتة جوه الدايرة (نسخة بشوي المعتمدة 7:51 م).

- الصور الأصلية اللي بعتها بشوي (base64 في الريبو) — مفيش إعادة رسم ولا فلتر ولا تدوير.
- بس قص الهامش الزيادة حواليها (اتعمل قبل الرفع، والملفات في public/intro).
- الصورة كلها بتبان جوه الدايرة (contain) من غير أي قص، بمقاس 86% من قطر الدايرة.
- لون خلفية الدايرة = لون خلفية الصورة نفسها (أبيض للشريحة 1، #F8F9FB للشريحتين 2 و3).
- الناف بار مخفي على شاشات التعريف والسبلاش.
"""
from pathlib import Path
import base64

ROOT = Path(__file__).resolve().parent.parent
OV = ROOT / 'app-overlay'
AUTO = ROOT / 'src' / 'SareeAutoLocation.tsx'
CSS = ROOT / 'src' / 'style.css'
OUTDIR = ROOT / 'public' / 'intro'
OUTDIR.mkdir(parents=True, exist_ok=True)

for k in ('1', '2', '3'):
    src = OV / ('intro-%s.jpg.b64' % k)
    if src.exists():
        (OUTDIR / (k + '.jpg')).write_bytes(base64.b64decode(src.read_text().strip()))
print('443: صور الشرايح التلاتة اتكتبت في public/intro')

src = AUTO.read_text(encoding='utf-8')
pairs = [
    ("{ img: '/intro/shop.jpg', icon: 'bag'", "{ img: '/intro/1.jpg', icon: 'bag'"),
    ("{ img: '/intro/1.png', icon: 'bag'", "{ img: '/intro/1.jpg', icon: 'bag'"),
    ("{ img: '/intro/pay.jpg', icon: 'cash'", "{ img: '/intro/2.jpg', icon: 'cash'"),
    ("{ img: '/intro/2.png', icon: 'cash'", "{ img: '/intro/2.jpg', icon: 'cash'"),
    ("{ img: '/intro/3.png', icon: 'mark'", "{ img: '/intro/3.jpg', icon: 'mark'"),
]
for old, new in pairs:
    if old in src:
        src = src.replace(old, new, 1)
AUTO.write_text(src, encoding='utf-8')
print('443: مسارات الشرايح اتظبطت')

# كلاس الدايرة + خلفية الشريحة الأولى (أبيض)
src = AUTO.read_text(encoding='utf-8')
old_cls = "<div className=\"s3-intro-art is-photo\">"
new_cls = "<div className={'s3-intro-art is-photo is-circle'+(String(s2.img)==='/intro/1.jpg'?' is-bg-white':'')}>"
if old_cls in src:
    src = src.replace(old_cls, new_cls, 1)
elif "s3-intro-art is-photo'+(String(s2.img).indexOf('/intro/')===0" in src:
    import re
    src = re.sub(r"<div className=\{'s3-intro-art is-photo'\+\(String\(s2\.img\)[^}]*\}>", new_cls, src, count=1)
AUTO.write_text(src, encoding='utf-8')
print('443: كلاس الدايرة اتظبط')

CSS_BLOCK = """
/* ===== 443: صور شرائح التعريف جوه دايرة، 86% من القطر، مقصوصة بالدايرة زي المعاينة ===== */
#root .s3-intro.is-photo .s3-intro-art.is-circle{width:min(64vw,248px)!important;max-width:248px!important;
  height:min(64vw,248px)!important;max-height:248px!important;aspect-ratio:1/1!important;min-width:0!important;min-height:0!important;
  margin:56px auto 0!important;border-radius:50%!important;background:#F8F9FB!important;box-shadow:0 18px 44px rgba(10,37,80,.35)!important;
  overflow:hidden!important;display:grid!important;place-items:center!important;padding:0!important}
#root .s3-intro.is-photo .s3-intro-art.is-circle.is-bg-white{background:#fff!important}
#root .s3-intro.is-photo .s3-intro-art.is-circle img{width:86%!important;height:86%!important;
  max-width:86%!important;max-height:86%!important;min-width:0!important;min-height:0!important;
  object-fit:contain!important;object-position:center center!important;
  padding:0!important;margin:auto!important;display:block!important;border-radius:0!important;
  background:none!important;filter:none!important;transform:none!important}
body:has(.s3-intro) .mobile-bottom-nav:not(.saree-role-nav){display:none!important}
body:has(.saree-splash) .mobile-bottom-nav:not(.saree-role-nav){display:none!important}
"""
css = CSS.read_text(encoding='utf-8')
marker = '/* ===== 443:'
if marker in css:
    css = css[:css.index(marker)]
CSS.write_text(css.rstrip() + '\n' + CSS_BLOCK, encoding='utf-8')
print('443: ستايل الدايرة اتضاف')
