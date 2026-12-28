# -*- coding: utf-8 -*-
"""451: empty cart - real buttons, orange primary full width, two equal secondaries."""
from pathlib import Path

BLOCK = r"""/* ===== 451: empty cart actions (real buttons, white label on orange) ===== */
.saree-cart-empty-actions{display:grid!important;grid-template-columns:1fr 1fr!important;gap:10px!important;width:100%!important;max-width:420px!important;margin-top:6px!important}
.saree-cart-empty-btn{display:flex!important;align-items:center!important;justify-content:center!important;text-align:center!important;min-height:52px!important;padding:15px 12px!important;border:0!important;border-radius:14px!important;background:#5b6b7b!important;color:#fff!important;font:inherit!important;font-size:15px!important;font-weight:800!important;line-height:1.15!important;cursor:pointer!important}
.saree-cart-empty-actions .saree-cart-empty-btn.food{grid-column:1/-1!important;background:#FF5A1F!important;color:#fff!important}
.saree-cart-empty-btn:last-child:nth-child(2){grid-column:1/-1!important}
.app.dark .saree-cart-empty-actions .saree-cart-empty-btn{background:#46566a!important;color:#fff!important}
.app.dark .saree-cart-empty-actions .saree-cart-empty-btn.food{background:#FF5A1F!important}

/* ===== 451b: hot search chips - outline only, no fill, no shadow ===== */
html body .saree-chips.saree-hot button,.saree-chips.saree-hot button{
 box-sizing:border-box!important;
 border:1.5px solid #FF5A1F!important;
 background:transparent!important;
 background-image:none!important;
 color:#FF5A1F!important;
 box-shadow:none!important;
 padding:7.5px 16.5px!important;
 border-radius:999px!important;
 text-shadow:none!important;
 filter:none!important;
}
html body .saree-chips.saree-hot button:hover,html body .saree-chips.saree-hot button:focus,html body .saree-chips.saree-hot button:active,
.saree-chips.saree-hot button:hover,.saree-chips.saree-hot button:focus,.saree-chips.saree-hot button:active{
 border:1.5px solid #FF5A1F!important;background:transparent!important;color:#FF5A1F!important;box-shadow:none!important}
html body .app.dark .saree-chips.saree-hot button,.app.dark .saree-chips.saree-hot button{
 border:1.5px solid #FF5A1F!important;background:transparent!important;color:#FF5A1F!important;box-shadow:none!important}
"""

ROOT = Path(__file__).resolve().parent.parent
CSS = ROOT / 'src' / 'style.css'

TAGS = ('441', '442', '443', '450', '451', '452')

def _strip(css, tag, tags):
    """remove the block that starts at the tag comment, up to the next known tag or EOF"""
    marker = '/* ===== %s:' % tag
    i = css.find(marker)
    if i == -1:
        return css
    j = len(css)
    for t in tags:
        if t == tag:
            continue
        k = css.find('/* ===== %s:' % t, i + len(marker))
        if k != -1:
            j = min(j, k)
    return css[:i] + css[j:]


css = CSS.read_text(encoding='utf-8')
css = _strip(css, '451', TAGS)
css = css.rstrip() + '\n' + BLOCK
CSS.write_text(css, encoding='utf-8')
print('451: empty cart buttons added')
