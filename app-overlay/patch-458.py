# -*- coding: utf-8 -*-
"""458: no visible scrollbar anywhere in the app, and the floating «الإدارة» pill docked to the
corner so it stops covering the first column of the admin cards.

The grey strip on the admin list is the page scrollbar (RTL puts it on the left), the same
defect as the login button earlier tonight — it just moved to the list. The pill was floating
150 px above the bottom, right over the card content; it now sits just above the bottom nav
and the content keeps extra room under it.
"""
from pathlib import Path

BLOCK = r"""/* ===== 458: no visible scrollbar anywhere, «الإدارة» pill out of the card content ===== */
html,body{scrollbar-width:none!important;-ms-overflow-style:none!important}
html::-webkit-scrollbar,body::-webkit-scrollbar{width:0!important;height:0!important;display:none!important;background:transparent!important}
#root,#root *{scrollbar-width:none!important;-ms-overflow-style:none!important}
#root *::-webkit-scrollbar{width:0!important;height:0!important;display:none!important;background:transparent!important}
body:not(:has(.s3ops section)) .s3ops{bottom:calc(env(safe-area-inset-bottom, 0px) + 94px)!important;left:8px!important}
html body .s3ops>button{padding:6px 11px!important;font-size:11px!important}
#root main{padding-bottom:calc(190px + env(safe-area-inset-bottom, 0px))!important}
"""

ROOT = Path(__file__).resolve().parent.parent
CSS = ROOT / 'src' / 'style.css'

css = CSS.read_text(encoding='utf-8')
marker = '/* ===== 458:'
i = css.find(marker)
if i != -1:
    j = css.find('/* ===== ', i + len(marker))
    css = css[:i] + (css[j:] if j != -1 else '')
css = css.rstrip() + '\n' + BLOCK
CSS.write_text(css, encoding='utf-8')
print('458: scrollbars hidden app-wide, «الإدارة» pill docked to the corner')
