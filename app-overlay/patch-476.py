# -*- coding: utf-8 -*-
"""476: keep the role dock a fixed bottom bar.

462 dropped `saree-role-nav` and set `position:relative!important` on the role nav, which took it out
of the fixed bottom placement the base stylesheet gives `.mobile-bottom-nav`. The nav stayed in the
DOM but sat at the end of <body>, below the viewport. This restores fixed placement and a flex row.
"""
from pathlib import Path

BLOCK = r"""/* ===== 476: role dock stays fixed at the bottom ===== */
body .mobile-bottom-nav.s3-dock{position:fixed!important;left:0!important;right:0!important;bottom:0!important;top:auto!important;inset-inline:0!important;display:flex!important;flex-direction:row!important;align-items:flex-start!important;justify-content:space-between!important;width:100%!important;margin:0!important;box-sizing:border-box!important;z-index:2147483647!important;padding-bottom:calc(10px + env(safe-area-inset-bottom,0px))!important;transform:none!important}
body .mobile-bottom-nav.s3-dock>button{flex:1 1 0!important;min-width:0!important}
body .mobile-bottom-nav.s3-dock.s3-dock-admin>div.s3-dock-scroll{flex:1 1 auto!important;min-width:0!important}
"""

ROOT = Path(__file__).resolve().parent.parent
CSS = ROOT / 'src' / 'style.css'

css = CSS.read_text(encoding='utf-8')
marker = '/* ===== 476:'
i = css.find(marker)
if i != -1:
    j = css.find('/* ===== ', i + len(marker))
    css = css[:i] + (css[j:] if j != -1 else '')
css = css.rstrip() + '\n' + BLOCK
CSS.write_text(css, encoding='utf-8')
print('476: role dock pinned to the bottom')
