#!/usr/bin/env python3
"""536 — three defects found in the merchant/courier round on the web copy.

1. زر «إضافة منتج جديد» الكبير في المخزون مكانش بيعمل حاجة: بينادي
   getElementById('s3mm-add-product') والـid ده مش موجود في الصفحة، والفورم
   جوه «إدارة متقدمة» مقفول. بقى الـid على الفورم والزرار بيفتح القسم وينزل عليه.
2. كارت عرض المندوب أزراره بتتقص تحت شريط التنقل في الشاشات العريضة (شريط التنقل
   ثابت تحت ومفيش مسافة تحته على الديسكتوب).
3. شيت «صورة التسليم» عنوانه بيتقص من فوق لما المحتوى يطول أكتر من الشاشة.
"""

from pathlib import Path

APP = Path('src') / 'App.tsx'
STYLE = Path('src') / 'style.css'


def rep(path: Path, old: str, new: str, count: int = 1) -> None:
    text = path.read_text(encoding='utf-8')
    found = text.count(old)
    if found != count:
        raise SystemExit(f'patch-536: expected {count} match(es) of {old[:70]!r} in {path}, found {found}')
    path.write_text(text.replace(old, new), encoding='utf-8')


# 1) زرار «إضافة منتج جديد»: يفتح «إدارة متقدمة» وينزل على الفورم اللي بقى ليه id
rep(
    APP,
    """onClick={()=>{const el=document.getElementById('s3mm-add-product');if(el)el.scrollIntoView({behavior:'smooth',block:'start'});}}>إضافة منتج جديد""",
    """onClick={()=>{const d=document.querySelector('details.s3mm-adv') as HTMLDetailsElement|null;if(d)d.open=true;const el=document.getElementById('s3mm-add-product');if(el)el.scrollIntoView({behavior:'smooth',block:'start'});}}>إضافة منتج جديد""",
)
rep(
    APP,
    '<section className="panel form-panel"><h2>إضافة منتج جديد إلى المتجر</h2>',
    '<section className="panel form-panel" id="s3mm-add-product"><h2>إضافة منتج جديد إلى المتجر</h2>',
)

# 2 + 3) ستايل الشاشات العريضة
css = STYLE.read_text(encoding='utf-8')
css += """
/* 536: شريط التنقل ثابت تحت — على الشاشات العريضة مكنش فيه مسافة تحته فكان بيقص أزرار الكروت */
@media (min-width:900px){
  .app{padding-bottom:calc(118px + env(safe-area-inset-bottom,0px))!important}
  .app main{padding-bottom:calc(30px + env(safe-area-inset-bottom,0px))!important}
}
/* 536: شيت طويل (زي صورة التسليم) كان عنوانه بيتقص من فوق على الشاشات العريضة */
@media (min-width:900px){
  .overlay>.dialog.saree-item-sheet{max-height:calc(100dvh - 32px)!important;overflow-y:auto!important}
}
"""
STYLE.write_text(css, encoding='utf-8')

print('patch-536: ok — 3 fixes applied')
