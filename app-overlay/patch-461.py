# -*- coding: utf-8 -*-
"""461: the floating «الإدارة» pill gets its own gutter on the admin list screens, and the admin
lists keep room under them so the bottom nav never cuts the last card.

Beshoy picked this over hiding the pill: it stays floating and always visible, but the list cards
start 66 dp in from the left edge, so no card can ever pass under it. The pill is 53 wide at x=6,
so 66 leaves a clear 7 dp between the card edge and the button.
Room under the list is put in three places so it holds whatever the scroll container is.
"""
from pathlib import Path

BLOCK = r"""/* ===== 461: gutter for the «الإدارة» pill on admin lists, and room under the lists ===== */
body:has(.app.s3-role-admin) main:has(.order-card){padding-left:calc(40px + env(safe-area-inset-left, 0px))!important}
body:has(.s3-ucard) main{padding-left:calc(40px + env(safe-area-inset-left, 0px))!important}
body:has(.s3-ucard) .s3ops:not(:has(section)){left:calc(env(safe-area-inset-left, 0px) + 6px)!important}
#root main{padding-bottom:calc(210px + env(safe-area-inset-bottom, 0px))!important}
#root main > *:last-child{margin-bottom:calc(96px + env(safe-area-inset-bottom, 0px))!important}
#root main section.panel:last-of-type{padding-bottom:calc(72px + env(safe-area-inset-bottom, 0px))!important}
"""

ROOT = Path(__file__).resolve().parent.parent
CSS = ROOT / 'src' / 'style.css'

css = CSS.read_text(encoding='utf-8')
marker = '/* ===== 461:'
i = css.find(marker)
if i != -1:
    j = css.find('/* ===== ', i + len(marker))
    css = css[:i] + (css[j:] if j != -1 else '')
css = css.rstrip() + '\n' + BLOCK
CSS.write_text(css, encoding='utf-8')
print('461: pill gutter on admin lists, room under the lists')
