# -*- coding: utf-8 -*-
"""451: أزرار السلة الفارغة — أزرار حقيقية، الأساسي برتقالي بعرض كامل، والاتنين الثانويين جنب بعض."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSS = ROOT / 'src' / 'style.css'

BLOCK = r"""/* ===== 451: empty cart actions (real buttons, white label on orange) ===== */
.saree-cart-empty-actions{display:grid!important;grid-template-columns:1fr 1fr!important;gap:10px!important;width:100%!important;max-width:420px!important;margin-top:6px!important}
.saree-cart-empty-btn{display:flex!important;align-items:center!important;justify-content:center!important;text-align:center!important;min-height:52px!important;padding:15px 12px!important;border:0!important;border-radius:14px!important;background:#5b6b7b!important;color:#fff!important;font:inherit!important;font-size:15px!important;font-weight:800!important;line-height:1.15!important;cursor:pointer!important}
.saree-cart-empty-actions .saree-cart-empty-btn.food{grid-column:1/-1!important;background:#FF5A1F!important;color:#fff!important}
.saree-cart-empty-btn:last-child:nth-child(2){grid-column:1/-1!important}
.app.dark .saree-cart-empty-actions .saree-cart-empty-btn{background:#46566a!important;color:#fff!important}
.app.dark .saree-cart-empty-actions .saree-cart-empty-btn.food{background:#FF5A1F!important}
"""

css = CSS.read_text(encoding='utf-8')
for m in ('/* ===== 451:',):
    if m in css:
        css = css[:css.index(m)]
css = css.rstrip() + '\n' + BLOCK
CSS.write_text(css, encoding='utf-8')
print('patch-451: added')
