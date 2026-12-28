# -*- coding: utf-8 -*-
"""443: صورة شريحة «اطلب كل اللي بتحبه» جوه الدايرة (الصورة اللي بشوي بعتها زي ما هي).

- الصورة الأصلية بتتحط في public/intro/shop.jpg من ملف base64 (مفيش إعادة رسم ولا تعديل).
- الشريحة بتستخدم الصورة الجديدة، والدوايرة بتبقى دايرة بيضاء والصورة جوّاها 90% من الدايرة.
"""
from pathlib import Path
import base64

ROOT = Path(__file__).resolve().parent.parent
OV = ROOT / 'app-overlay'
AUTO = ROOT / 'src' / 'SareeAutoLocation.tsx'
CSS = ROOT / 'src' / 'style.css'
OUT = ROOT / 'public' / 'intro' / 'shop.jpg'
OUT2 = ROOT / 'public' / 'intro' / 'pay.jpg'

OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_bytes(base64.b64decode((OV / 'intro-shop.jpg.b64').read_text().strip()))
OUT2.write_bytes(base64.b64decode((OV / 'intro-pay.jpg.b64').read_text().strip()))
print('443: صورة الشريحة اتكتبت', OUT.stat().st_size, 'بايت')

src = AUTO.read_text(encoding='utf-8')
if '/intro/shop.jpg' not in src:
    old = "{ img: '/intro/1.png', icon: 'bag', t: 'اطلب كل اللي بتحبه'"
    new = "{ img: '/intro/shop.jpg', icon: 'bag', t: 'اطلب كل اللي بتحبه'"
    assert old in src
    src = src.replace(old, new, 1)
    AUTO.write_text(src, encoding='utf-8')
    print('443: مسار الصورة اتغيّر في الشريحة')

old_pay = "{ img: '/intro/2.png', icon: 'cash', t: 'دفع سهل وسريع'"
new_pay = "{ img: '/intro/pay.jpg', icon: 'cash', t: 'دفع سهل وسريع'"
if old_pay in src:
    src = src.replace(old_pay, new_pay, 1)
    AUTO.write_text(src, encoding='utf-8')
    print('443: صورة شريحة الدفع اتغيّرت')

# كلاس زيادة للشريحة اللي فيها الصورة الجديدة بس
if 'is-circle' not in src:
    old2 = '<div className="s3-intro-art is-photo">'
    if old2 in src:
        src = src.replace(old2, "<div className={'s3-intro-art is-photo'+(String(s2.img).indexOf('/intro/')===0&&String(s2.img).indexOf('.jpg')>0?' is-circle':'')}>", 1)
        AUTO.write_text(src, encoding='utf-8')
        print('443: كلاس is-circle اتضاف')
    else:
        print('443: ملاحظة — كلاس الشريحة مش زي المتوقع، الشكل هيتظبط من CSS')

src = AUTO.read_text(encoding='utf-8')
src = src.replace("(s2.img==='/intro/shop.jpg'?' is-circle':'')", "(String(s2.img).indexOf('/intro/')===0&&String(s2.img).indexOf('.jpg')>0?' is-circle':'')")
AUTO.write_text(src, encoding='utf-8')

CSS_BLOCK = """
/* ===== 443: شريحة «اطلب كل اللي بتحبه» — الصورة جوه دايرة، 90% من الدايرة ===== */
#root .s3-intro-art.is-circle{width:78%!important;max-width:330px!important;aspect-ratio:1/1!important;
  height:auto!important;min-height:0!important;margin:56px auto 0!important;border-radius:50%!important;
  background:#fff!important;box-shadow:0 18px 44px rgba(10,37,80,.35)!important;overflow:hidden!important;
  display:grid!important;place-items:center!important}
body:has(.s3-intro) .mobile-bottom-nav:not(.saree-role-nav){display:none!important}
body:has(.saree-splash) .mobile-bottom-nav:not(.saree-role-nav){display:none!important}
#root .s3-intro-art.is-circle img{width:90%!important;height:90%!important;max-width:90%!important;
  max-height:90%!important;object-fit:contain!important;padding:0!important;margin:0 auto!important;display:block}
"""
css = CSS.read_text(encoding='utf-8')
marker = '/* ===== 443:'
if marker in css:
    css = css[:css.index(marker)]
CSS.write_text(css.rstrip() + '\n' + CSS_BLOCK, encoding='utf-8')
print('443: ستايل الدايرة اتضاف')
