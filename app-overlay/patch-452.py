# -*- coding: utf-8 -*-
"""452: white label text on every orange button (same orange, same size, same radius)."""
from pathlib import Path

BLOCK = r"""/* ===== 452: white labels on every orange button ===== */
#root#root#root .primary,
#root#root#root button.primary,
#root#root#root .add,
#root#root#root .cart-btn,
#root#root#root .saree-btn.lime,
#root#root#root .s2-btn.lime,
#root#root#root .saree-add-btn,
#root#root#root .saree-addon-plus,
#root#root#root .saree-add-item-plus,
#root#root#root .saree-pay-check,
#root#root#root .saree-captain-btn.chat,
#root#root#root .saree-drv-btn.call,
#root#root#root .s3-gps,
#root#root#root .s3-save,
#root#root#root .s3-trip-confirm,
#root#root#root .head-login,
#root#root#root .saree-login .saree-login-submit,
#root#root#root .saree-login-submit,
#root#root#root .drawer-account .login-btn,
#root#root#root .saree-update-go,
#root#root#root .saree-cartbar-btn,
#root#root#root .saree-confirm-btn,
:root:root:root .primary,
:root:root:root button.primary,
:root:root:root .add,
:root:root:root .cart-btn,
:root:root:root .saree-btn.lime,
:root:root:root .s2-btn.lime,
:root:root:root .saree-add-btn,
:root:root:root .saree-addon-plus,
:root:root:root .saree-add-item-plus,
:root:root:root .saree-pay-check,
:root:root:root .saree-captain-btn.chat,
:root:root:root .saree-drv-btn.call,
:root:root:root .s3-gps,
:root:root:root .s3-save,
:root:root:root .s3-trip-confirm,
:root:root:root .head-login,
:root:root:root .saree-login .saree-login-submit,
:root:root:root .saree-login-submit,
:root:root:root .drawer-account .login-btn,
:root:root:root .saree-update-go,
:root:root:root .saree-cartbar-btn,
:root:root:root .saree-confirm-btn{color:#fff!important}
#root#root#root .primary svg,
#root#root#root button.primary svg,
#root#root#root .add svg,
#root#root#root .cart-btn svg,
#root#root#root .saree-btn.lime svg,
#root#root#root .s2-btn.lime svg,
#root#root#root .saree-add-btn svg,
#root#root#root .saree-addon-plus svg,
#root#root#root .saree-add-item-plus svg,
#root#root#root .saree-pay-check svg,
#root#root#root .saree-captain-btn.chat svg,
#root#root#root .saree-drv-btn.call svg,
:root:root:root .primary svg,
:root:root:root button.primary svg,
:root:root:root .add svg,
:root:root:root .cart-btn svg,
:root:root:root .saree-btn.lime svg,
:root:root:root .s2-btn.lime svg,
:root:root:root .saree-add-btn svg,
:root:root:root .saree-addon-plus svg,
:root:root:root .saree-add-item-plus svg,
:root:root:root .saree-pay-check svg,
:root:root:root .saree-captain-btn.chat svg,
:root:root:root .saree-drv-btn.call svg{color:#fff!important;stroke:currentColor!important}
"""

ROOT = Path(__file__).resolve().parent.parent
CSS = ROOT / 'src' / 'style.css'

css = CSS.read_text(encoding='utf-8')
marker = '/* ===== 452:'
i = css.find(marker)
if i != -1:
    j = css.find('/* ===== ', i + len(marker))
    css = css[:i] + (css[j:] if j != -1 else '')
css = css.rstrip() + '\n' + BLOCK
CSS.write_text(css, encoding='utf-8')
print('452: white button labels added')
