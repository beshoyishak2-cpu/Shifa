#!/usr/bin/env python3
"""patch-482: شاشة الدخول — البلوك العلوي برتقالي والشنطة في اللوجو كحلي.

1) البلوك العلوي في شاشة الدخول (اللوجو + «أهلاً بيك في سريع» + السطر تحته) بيتحول من كحلي لبرتقالي.
2) نفس رسمة اللوجو بالحرف (نفس المسارات والوضع والمقاس) — اللي بيتغيّر لون الشنطة بس
   من برتقالي لكحلي، في نسخة جديدة من الملف، وشاشة الدخول هي اللي بتستخدمها.
3) السطر تحت العنوان بيتحول من رمادي مايل للأزرق لأبيض ٩٢٪ عشان يبان على البرتقالي.
4) مفيش أي تغيير تاني في الشاشة.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APP = ROOT / 'src' / 'App.tsx'
CSS = ROOT / 'src' / 'style.css'
MARK = ROOT / 'public' / 'brand' / 'sari3-mark-w.svg'
NAVY = ROOT / 'public' / 'brand' / 'sari3-mark-w-navybag.svg'

app = APP.read_text(encoding='utf-8')
css = CSS.read_text(encoding='utf-8')

# 1) نسخة اللوجو: نفس الرسمة، الشنطة كحلي
assert MARK.exists(), 'brand mark missing'
svg = MARK.read_text(encoding='utf-8')
navy = svg.replace('fill="#FF5A1F"', 'fill="#0F172A"')
assert navy != svg, 'bag colour anchor'
NAVY.write_text(navy, encoding='utf-8')

# 2) شاشة الدخول تستخدم النسخة دي
old = 'className="s3auth-logo s3auth-logo-d" src="/brand/sari3-mark-w.svg"'
assert app.count(old) == 1, 'login logo anchor'
app = app.replace(old, 'className="s3auth-logo s3auth-logo-d" src="/brand/sari3-mark-w-navybag.svg"', 1)
APP.write_text(app, encoding='utf-8')

# 3) الستايل
css_add = '''
/* patch-482: شاشة الدخول — البلوك العلوي برتقالي والسطر تحته أبيض */
#root .s3auth-head{background:#FF5A1F!important}
#root .s3auth-sub{color:#fff!important;opacity:.92!important}
'''
if 'patch-482: شاشة الدخول' not in css:
    css = css.rstrip() + '\n' + css_add
CSS.write_text(css, encoding='utf-8')

print('patch-482 applied (login head orange, navy bag logo)')
