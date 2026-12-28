# -*- coding: utf-8 -*-
"""462: the customer dock bar for the other three roles.

Customer bar is the reference: floating white pill with a baked wave, a fixed orange circle in the
notch, the active tab navy with a small orange dot. Each role gets its own wave so the notch sits
under its own circle:
  المندوب  5 slots, circle in the middle        (notch 50%)
  التاجر   4 slots, circle on the 2nd from right (notch 62.5%)
  الإدارة  the eight tabs scroll in one row, circle pinned at 50%
The role nav stops using `saree-role-nav` so the customer bar CSS (patch 450) applies to it.
"""
import base64
from pathlib import Path

W, H, R = 374, 100, 38
NOTCH_HALF = 56.5
DIP = 14.0


def wave(center_frac: float) -> str:
    c = W * center_frac
    l, r = c - NOTCH_HALF, c + NOTCH_HALF
    # pill body from the top edge, with a smooth dip around the notch
    d = (
        f"M0 52 A{R} {R} 0 0 1 {R} {DIP} L{l - 6:.1f} {DIP} "
        f"C{l - 1:.1f} {DIP} {l + 2:.1f} 0 {c:.1f} 0 "
        f"C{r - 2:.1f} 0 {r + 1:.1f} {DIP} {r + 6:.1f} {DIP} "
        f"L{W - R} {DIP} A{R} {R} 0 0 1 {W} 52 "
        f"A{R} {R} 0 0 1 {W - R} {90} L{R} 90 A{R} {R} 0 0 1 0 52 Z"
    )
    shadows = []
    for dy, op in ((2, .07), (5, .05), (9, .04)):
        shadows.append(
            f'<path d="{d}" fill="#0F172A" opacity="{op}" transform="translate(0 {dy})"/>'
        )
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" '
        f'preserveAspectRatio="none">' + "".join(shadows) +
        f'<path d="{d}" fill="#fff"/></svg>'
    )
    return 'data:image/svg+xml;base64,' + base64.b64encode(svg.encode()).decode()


WAVE_CENTER = wave(0.5)
WAVE_MERCHANT = wave(0.625)

BLOCK = r"""/* ===== 462: customer dock bar for merchant, courier and admin ===== */
body .mobile-bottom-nav.s3-dock{position:relative!important}
body .mobile-bottom-nav.s3-dock::before{background-image:url("__WAVE_CENTER__")!important}
body .mobile-bottom-nav.s3-dock.s3-dock-merchant::before{background-image:url("__WAVE_MERCHANT__")!important}
body .mobile-bottom-nav.s3-dock.dark::before{background-image:url("__WAVE_CENTER_DARK__")!important}
body .mobile-bottom-nav.s3-dock.dark.s3-dock-merchant::before{background-image:url("__WAVE_MERCHANT_DARK__")!important}
body .mobile-bottom-nav.s3-dock .s3-dock-gap{flex:1 1 0!important;position:relative!important;min-width:0!important}
body .mobile-bottom-nav.s3-dock .s3-dock-gap button.s3-dock-primary{position:absolute!important;top:1px!important;left:50%!important;transform:translateX(-50%)!important;width:54px!important;height:54px!important;min-height:0!important;padding:0!important;border:0!important;border-radius:50%!important;background:#FF5A1F!important;color:#fff!important;display:grid!important;place-items:center!important;box-shadow:0 8px 20px rgba(255,90,31,.35)!important}
body .mobile-bottom-nav.s3-dock .s3-dock-gap button.s3-dock-primary .nav-cart-wrap{position:static!important;width:54px!important;height:54px!important;display:grid!important;place-items:center!important;background:0 0!important;box-shadow:none!important;border-radius:0!important;margin:0!important;transform:none!important}
body .mobile-bottom-nav.s3-dock .s3-dock-gap button.s3-dock-primary svg{width:24px!important;height:24px!important;color:#fff!important;stroke:#fff!important}
body .mobile-bottom-nav.s3-dock.dark .s3-dock-gap button.s3-dock-primary{background:#131c2e!important;box-shadow:inset 0 0 0 2px #FF5A1F,0 0 22px rgba(255,90,31,.35)!important}
body .mobile-bottom-nav.s3-dock.dark .s3-dock-gap button.s3-dock-primary svg{color:#FF5A1F!important;stroke:#FF5A1F!important}
/* admin: the eight tabs scroll, the circle stays pinned in the middle */
body .mobile-bottom-nav.s3-dock.s3-dock-admin .s3-dock-scroll{display:flex!important;align-items:stretch!important;gap:3px!important;width:100%!important;overflow-x:auto!important;overflow-y:hidden!important;scrollbar-width:none!important;-webkit-overflow-scrolling:touch!important}
body .mobile-bottom-nav.s3-dock.s3-dock-admin .s3-dock-scroll::-webkit-scrollbar{width:0!important;height:0!important;display:none!important}
body .mobile-bottom-nav.s3-dock.s3-dock-admin .s3-dock-scroll>button{flex:0 0 20%!important;min-width:72px!important}
body .mobile-bottom-nav.s3-dock.s3-dock-admin .s3-dock-pin{position:absolute!important;top:1px!important;left:50%!important;transform:translateX(-50%)!important;z-index:2!important}
"""

BLOCK = (BLOCK
         .replace('__WAVE_CENTER__', WAVE_CENTER)
         .replace('__WAVE_MERCHANT__', WAVE_MERCHANT)
         .replace('__WAVE_CENTER_DARK__', WAVE_CENTER)
         .replace('__WAVE_MERCHANT_DARK__', WAVE_MERCHANT))

ROOT = Path(__file__).resolve().parent.parent
CSS = ROOT / 'src' / 'style.css'
APP = ROOT / 'src' / 'App.tsx'

css = CSS.read_text(encoding='utf-8')
marker = '/* ===== 462:'
i = css.find(marker)
if i != -1:
    j = css.find('/* ===== ', i + len(marker))
    css = css[:i] + (css[j:] if j != -1 else '')
css = css.rstrip() + '\n' + BLOCK
CSS.write_text(css, encoding='utf-8')

src = APP.read_text(encoding='utf-8')
old_start = "{role!=='customer'&&barItems.length>0&&!modal&&createPortal((<nav className={`mobile-bottom-nav saree-role-nav"
k = src.find(old_start)
if k == -1:
    print('462: role nav render not found — App.tsx untouched')
else:
    end = src.find('</nav>),document.body)}', k) + len('</nav>),document.body)}')
    new = (
        "{role!=='customer'&&barItems.length>0&&!modal&&(()=>{"
        "const PR:any={merchant:'orders',driver:'overview',admin:'overview'};"
        "const pid=PR[role]||barItems[0][0];"
        "const pit:any=barItems.find(([id]:any)=>id===pid)||barItems[0];"
        "const PI:any=pit[2];"
        "const rest:any[]=barItems.filter(([id]:any)=>id!==pid);"
        "const isAct=(id:string)=>(modal==='performance'?id==='performance':tab===id);"
        "const one=(it:any)=>{const [id,label,Icon]=it;return <button key={id} className={isAct(id)?'active':''} aria-current={isAct(id)?'page':undefined} onClick={()=>goTab(id)}><span className=\"s3-tab-ico\"><Icon size={20}/></span><span>{label}</span></button>};"
        "const prim=<span key=\"__dock_primary\" className=\"s3-dock-gap\"><button type=\"button\" className={'s3-dock-primary'+(isAct(pid)?' active':'')} aria-label={String(pit[1])} aria-current={isAct(pid)?'page':undefined} onClick={()=>goTab(pid)}><span className=\"nav-cart-wrap\"><span className=\"s3-tab-ico\"><PI size={22}/></span></span></button></span>;"
        "const mid=Math.ceil(rest.length/2);"
        "return createPortal((<nav className={`mobile-bottom-nav s3-dock s3-dock-${role}${dark?' dark':''}`} aria-label=\"التنقل الرئيسي\">"
        "{role==='admin'?<><div className=\"s3-dock-scroll\">{rest.map(one)}</div><span className=\"s3-dock-pin\">{prim}</span></>:<>{rest.slice(0,mid).map(one)}{prim}{rest.slice(mid).map(one)}</>}"
        "</nav>),document.body)})()}"
    )
    src = src[:k] + new + src[end:]
    APP.write_text(src, encoding='utf-8')
    print('462: role nav now renders the customer dock bar')
