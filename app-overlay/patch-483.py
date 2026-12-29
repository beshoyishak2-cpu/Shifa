#!/usr/bin/env python3
"""patch-483: مساحة الحالة — شريط البحث المثبت يتغطى فوقه، وصف الهيدر ينزل تحتها.

المشكلة: لما سطر العنوان يسكرول، شريط البحث بيثبت بـposition:fixed وtop = env(safe-area-inset-top)،
فالشريط اللي فوقه (بارتفاع مساحة الحالة) بيفضل شفاف، والصفحة بتسكرول تحته فالمحتوى بيبان فوقه.

الحل: الشريط يفضل في نفس مكانه، ونضيف خلفية بنفس لون الهيدر تملأ مساحة الحالة فوقه
(عبر ::before بـbottom:100% وارتفاع = مساحة الحالة). مفيش أي تغيير في المقاسات أو الترتيب.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSS = ROOT / 'src' / 'style.css'

css = CSS.read_text(encoding='utf-8')

css_add = '''
/* patch-483: مساحة الحالة فوق شريط البحث المثبت تتغطى بلون الهيدر */
#root .s3h-searchbar.s3h-pinned{top:var(--s3-safe-top,env(safe-area-inset-top,0px))!important}
#root .s3h-searchbar.s3h-pinned::before{content:"";position:absolute;left:0;right:0;bottom:100%;height:var(--s3-safe-top,env(safe-area-inset-top,0px));background:#FF5A1F}
#root .app.dark .s3h-searchbar.s3h-pinned::before{background:#16202E}
/* patch-483: صف الهيدر العلوي ينزل تحت مساحة الحالة (الجرس و«تسجيل الدخول» والقائمة) */
#root header.s3h-hero{padding-top:calc(12px + var(--s3-safe-top,env(safe-area-inset-top,0px)))!important}
'''

if 'patch-483' not in css:
    css = css.rstrip() + '\n' + css_add
CSS.write_text(css, encoding='utf-8')

print('patch-483 applied (pinned search bar covers the status bar area)')
