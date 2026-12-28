# -*- coding: utf-8 -*-
"""463: the customer dock bar the user approved — four tabs and the cart circle in the middle.

Search leaves the bar (it lives in the header) and the wallet tab joins it. Right to left, the
way the app reads: الرئيسية، طلباتي، [السلة]، المحفظة، حسابي. The cart stays the third child, so the
wave notch and the circle keep their geometry.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APP = ROOT / 'src' / 'App.tsx'

START = "{role==='customer'&&!modal&&createPortal((<nav className={`mobile-bottom-nav"
END = '</nav>),document.body)}'

BTN = (
    ' <button className={{tab===\'{id}\'?\'active\':\'\'}} aria-current={{tab===\'{id}\'?\'page\':undefined}} '
    'onClick={{()=>{{setTab(\'{id}\');setSelectedStore(null)}}}}><span className="s3-tab-ico"><{icon} size={{20}}/></span>'
    '<span>{label}</span></button>\n'
)

CART = (
    ' <button className={tab===\'cart\'?\'active\':\'\'} aria-current={tab===\'cart\'?\'page\':undefined} '
    'onClick={()=>{setTab(\'cart\');setSelectedStore(null)}}><span className="nav-cart-wrap"><span className="s3-tab-ico">'
    '<ShoppingCart size={20}/></span>{count>0&&!cartBarOn&&<i className="nav-cart-badge saree-nav-count">{count>99?\'99+\':count}</i>}'
    '</span><span>السلة</span></button>\n'
)

NEW = (
    START
    + "${searchKeyboardOpen?' keyboard-open':''}${dark?' dark':''}`} aria-label=\"التنقل الرئيسي\">\n"
    + BTN.format(id='home', icon='Home', label='الرئيسية')
    + BTN.format(id='orders', icon='ClipboardList', label='طلباتي')
    + CART
    + BTN.format(id='wallet', icon='Wallet', label='المحفظة')
    + BTN.format(id='profile', icon='UserRound', label='حسابي')
    + ' ' + END
)

src = APP.read_text(encoding='utf-8')
a = src.find(START)
if a == -1:
    print('463: customer nav not found')
else:
    b = src.find(END, a) + len(END)
    src = src[:a] + NEW + src[b:]
    APP.write_text(src, encoding='utf-8')
    print('463: customer bar is now four tabs + the cart circle')
