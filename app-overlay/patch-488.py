#!/usr/bin/env python3
"""patch-488: أزرار الشريط السفلي تقفل المفضلة وتفتح التاب اللي اتضغط.

المشكلة: شاشة المفضلة overlay فوق المحتوى، والشريط السفلي بقى ظاهر جواها (patch-485)،
فأزرار الشريط كانت بتغيّر `tab` بس وماكانتش بتقفل `modal` — فالعميل يفضل شايف المفضلة.

الحل: أزرار العميل في الشريط تستخدم `goTab` (اللي بتقفل المودال وتغيّر التاب)،
زي ما باقي الأدوار بتعمل. زر «المفضلة» بيفضل زي ما هو لأنه هو اللي بيفتحها.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APP = ROOT / 'src' / 'App.tsx'
app = APP.read_text(encoding='utf-8')

pairs = [
    ("onClick={()=>{setTab('home');setSelectedStore(null)}}", "onClick={()=>goTab('home')}"),
    ("onClick={()=>{setTab('cart');setSelectedStore(null)}}", "onClick={()=>goTab('cart')}"),
    ("onClick={()=>{setTab('orders');setSelectedStore(null)}}", "onClick={()=>goTab('orders')}"),
    ("onClick={()=>{setTab('profile');setSelectedStore(null)}}", "onClick={()=>goTab('profile')}"),
]
for old, new in pairs:
    if old in app:
        assert app.count(old) == 1, 'anchor not unique: ' + old
        app = app.replace(old, new, 1)

APP.write_text(app, encoding='utf-8')
print('patch-488 applied (bottom dock tabs close the favorites sheet)')
