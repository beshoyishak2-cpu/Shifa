#!/usr/bin/env python3
"""patch-484: شاشة «المفضلة» تملأ الشاشة لآخرها.

المشكلة: شاشة المفضلة بتترندر كـdialog.saree-item-sheet، والقاعدة العامة
`.overlay .dialog{max-height:calc(100dvh - 24px - env(safe-area-inset-bottom,0px))}`
بتقصّرها 24px، وكمان قاعدة
`.panel,...,.saree-item-sheet,.dialog,...{border-radius:var(--r-card)}`
بترجّع الحواف المدورة (24px) بعد ما كانت متصفّرة. النتيجة: شريط رمادي تحت
الكارت وظل الزرار باين من وراه.

الحل: نرجّع الشاشة كاملة (height/max-height = 100dvh) بحواف مصفّرة، ونضيف
الـsafe-area السفلية كـpadding جوه الشاشة. مفيش أي تغيير في المحتوى أو التصميم.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSS = ROOT / 'src' / 'style.css'

css = CSS.read_text(encoding='utf-8')

css_add = '''
/* patch-484: شاشة المفضلة تملأ الشاشة لآخرها — من غير شريط ولا حواف مدورة تحت */
#root .overlay .dialog.saree-item-sheet{height:100dvh!important;max-height:100dvh!important;border-radius:0!important;padding-bottom:env(safe-area-inset-bottom,0px)!important}
#root .overlay:has(.saree-item-sheet){padding:0!important;place-items:stretch!important}
/* patch-484: رأس شاشة المفضلة ينزل تحت شريط الحالة (السهم والعنوان) */
#root .overlay .dialog.saree-item-sheet .saree-sheet-head{position:relative!important;z-index:2!important;padding-top:calc(20px + max(env(safe-area-inset-top,0px),28px))!important}
/* patch-484: دايرة الرجوع كاملة جوه الشاشة — مساحة فوق وشمال وظل خفيف نضيف */
#root .overlay .dialog.saree-item-sheet .saree-sheet-head .saree-circle-btn{inset-inline-end:18px!important;top:calc(12px + max(env(safe-area-inset-top,0px),28px))!important;box-shadow:0 2px 8px rgba(15,23,42,.10)!important}
'''

if 'patch-484' not in css:
    css = css.rstrip() + '\n' + css_add
CSS.write_text(css, encoding='utf-8')

print('patch-484 applied (favorites sheet fills the screen; header sits below the status bar)')
