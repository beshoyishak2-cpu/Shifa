# -*- coding: utf-8 -*-
"""453: keep the cart glyph painted inside the notch circle (dark mode first paint)."""
from pathlib import Path

BLOCK = r"""/* ===== 453: keep the cart glyph painted inside the circle (dark mode) ===== */
html body .mobile-bottom-nav .nav-cart-wrap svg,
html body .mobile-bottom-nav .nav-cart-wrap .s3-tab-ico{transform:translateZ(0)!important;backface-visibility:hidden!important;will-change:transform!important}
"""

ROOT = Path(__file__).resolve().parent.parent
CSS = ROOT / 'src' / 'style.css'

css = CSS.read_text(encoding='utf-8')
marker = '/* ===== 453:'
i = css.find(marker)
if i != -1:
    j = css.find('/* ===== ', i + len(marker))
    css = css[:i] + (css[j:] if j != -1 else '')
css = css.rstrip() + '\n' + BLOCK
CSS.write_text(css, encoding='utf-8')
print('453: dark cart glyph paint fix added')
