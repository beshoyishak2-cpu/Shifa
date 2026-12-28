# -*- coding: utf-8 -*-
"""477: role dock - approved merchant, courier and admin bars."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSS = ROOT / 'src' / 'style.css'
APP = ROOT / 'src' / 'App.tsx'

BLOCK = r"""/* ===== local: dock side breathing room (merchant feedback 2026-12-29) ===== */
body .mobile-bottom-nav.s3-dock{padding-left:26px!important;padding-right:26px!important;column-gap:4px!important}
body .mobile-bottom-nav.s3-dock>button{padding:0!important;row-gap:2px!important;justify-content:flex-start!important;align-items:center!important}
body .mobile-bottom-nav.s3-dock>button>span.s3-tab-ico{margin-bottom:0!important;height:22px!important;display:flex!important;align-items:center!important;justify-content:center!important}
body .mobile-bottom-nav.s3-dock>button>span:not(.s3-tab-ico):not(.nav-cart-wrap){font-size:10px!important;letter-spacing:-.35px!important;line-height:1.12!important;white-space:normal!important;overflow:visible!important;text-overflow:clip!important;max-width:100%!important;text-align:center!important;display:block!important;word-break:normal!important}
body .mobile-bottom-nav.s3-dock.s3-dock-admin>div.s3-dock-scroll{padding-left:26px!important;padding-right:26px!important;gap:6px!important}
body .mobile-bottom-nav.s3-dock.s3-dock-admin>div.s3-dock-scroll>button{flex:0 0 auto!important;min-width:74px!important;padding:0 2px!important;row-gap:2px!important}
body .mobile-bottom-nav.s3-dock.s3-dock-admin .s3-dock-scroll>button>span.s3-tab-ico{height:22px!important;display:flex!important;align-items:center!important;justify-content:center!important}
body .mobile-bottom-nav.s3-dock.s3-dock-admin .s3-dock-scroll>button>span:not(.s3-tab-ico){font-size:10px!important;letter-spacing:-.35px!important;line-height:1.12!important;white-space:nowrap!important;text-align:center!important;display:block!important}
/* local: dock geometry matches customer bar (8px side/bottom inset) */
body .mobile-bottom-nav.s3-dock{left:8px!important;right:8px!important;bottom:8px!important;width:auto!important;inset-inline:8px!important;inset-block-end:8px!important}
body .mobile-bottom-nav.s3-dock.s3-dock-admin>div.s3-dock-scroll{padding-left:26px!important;padding-right:26px!important}
/* local: hide dock scrollbar (only the dock's own scroll row) */
body .mobile-bottom-nav.s3-dock .s3-dock-scroll{scrollbar-width:none!important;-ms-overflow-style:none!important}
body .mobile-bottom-nav.s3-dock .s3-dock-scroll::-webkit-scrollbar{width:0!important;height:0!important;display:none!important;background:transparent!important}
body .mobile-bottom-nav.s3-dock .s3-dock-scroll::-webkit-scrollbar-thumb{background:transparent!important;display:none!important}
/* local: no page scrollbar / stray strip at the screen edges */
html,body,#root{overflow-x:hidden!important}
html::-webkit-scrollbar,body::-webkit-scrollbar,#root::-webkit-scrollbar{width:0!important;height:0!important;display:none!important;background:transparent!important}
html::-webkit-scrollbar-thumb,body::-webkit-scrollbar-thumb,#root::-webkit-scrollbar-thumb{background:transparent!important;display:none!important}
body{scrollbar-width:none!important;-ms-overflow-style:none!important}
/* local: clean backing under the dock so page content does not show at the bottom edge */
body .mobile-bottom-nav.s3-dock::after{content:""!important;position:absolute!important;left:-8px!important;right:-8px!important;bottom:-8px!important;height:9px!important;background:#F8FAFC!important;z-index:-1!important;pointer-events:none!important;border-radius:0!important}
body .mobile-bottom-nav.s3-dock.dark::after{background:#0C1323!important}
/* local: clip the admin scroll row to the pill's rounded ends */
body .mobile-bottom-nav.s3-dock.s3-dock-admin>div.s3-dock-scroll{clip-path:inset(0 round 30px)!important}
/* local: backing covers the corner areas outside the pill so no page content peeks through */
body .mobile-bottom-nav.s3-dock::after{top:0!important;bottom:-8px!important;left:-8px!important;right:-8px!important;height:auto!important}
/* local: admin row split into two scroll groups either side of the circle */
body .mobile-bottom-nav.s3-dock.s3-dock-admin{display:flex!important;flex-direction:row!important;align-items:flex-start!important;justify-content:space-between!important;gap:0!important;padding-left:0!important;padding-right:0!important}
body .mobile-bottom-nav.s3-dock.s3-dock-admin>div.s3-dock-scroll{flex:1 1 0!important;min-width:0!important;width:auto!important;display:flex!important;align-items:stretch!important;overflow-x:auto!important;overflow-y:hidden!important;clip-path:none!important;gap:6px!important}
body .mobile-bottom-nav.s3-dock.s3-dock-admin>div.s3-dock-scroll-r{padding-right:26px!important;padding-left:34px!important}
body .mobile-bottom-nav.s3-dock.s3-dock-admin>div.s3-dock-scroll-l{padding-left:26px!important;padding-right:34px!important}
/* local: admin groups stop short of the circle (never under it) */
body .mobile-bottom-nav.s3-dock.s3-dock-admin>div.s3-dock-scroll{flex:0 0 calc(50% - 35px)!important;width:auto!important}
body .mobile-bottom-nav.s3-dock.s3-dock-admin>div.s3-dock-scroll-r{padding-right:26px!important;padding-left:2px!important}
body .mobile-bottom-nav.s3-dock.s3-dock-admin>div.s3-dock-scroll-l{padding-left:26px!important;padding-right:2px!important}
/* local: admin two tabs per side at rest */
body .mobile-bottom-nav.s3-dock.s3-dock-admin>div.s3-dock-scroll{flex:0 0 calc(50% - 33px)!important}
body .mobile-bottom-nav.s3-dock.s3-dock-admin>div.s3-dock-scroll>button{flex:0 0 56px!important;min-width:56px!important;max-width:56px!important;padding:0!important}
body .mobile-bottom-nav.s3-dock.s3-dock-admin .s3-dock-scroll>button>span:not(.s3-tab-ico){font-size:9px!important;letter-spacing:-.4px!important;white-space:nowrap!important;overflow:hidden!important;text-overflow:ellipsis!important;max-width:56px!important}
body .mobile-bottom-nav.s3-dock.s3-dock-admin>div.s3-dock-scroll{flex:0 0 calc(50% - 37px)!important}
/* local: clip each admin group's outer end to the pill curve */
body .mobile-bottom-nav.s3-dock.s3-dock-admin>div.s3-dock-scroll-r{clip-path:inset(0 round 0 34px 34px 0)!important}
body .mobile-bottom-nav.s3-dock.s3-dock-admin>div.s3-dock-scroll-l{clip-path:inset(0 round 34px 0 0 34px)!important}
/* local: admin groups sized to whole tabs so no partial item shows at the ends */
body .mobile-bottom-nav.s3-dock.s3-dock-admin>div.s3-dock-scroll{flex:0 0 144px!important;scroll-snap-type:x mandatory!important}
body .mobile-bottom-nav.s3-dock.s3-dock-admin>div.s3-dock-scroll>button{scroll-snap-align:start!important}
/* local: admin groups exact two-tab width, gutters as margins so no sliver */
body .mobile-bottom-nav.s3-dock.s3-dock-admin>div.s3-dock-scroll{flex:0 0 118px!important;padding:0!important;gap:6px!important}
body .mobile-bottom-nav.s3-dock.s3-dock-admin>div.s3-dock-scroll-r{margin-right:26px!important}
body .mobile-bottom-nav.s3-dock.s3-dock-admin>div.s3-dock-scroll-l{margin-left:26px!important}
/* local: admin icons-only, all 7 tabs visible at once */
body .mobile-bottom-nav.s3-dock.s3-dock-admin>div.s3-dock-scroll{flex:0 0 148px!important;overflow:hidden!important;justify-content:space-around!important;gap:0!important;scroll-snap-type:none!important}
body .mobile-bottom-nav.s3-dock.s3-dock-admin>div.s3-dock-scroll-r{padding-right:12px!important;padding-left:0!important;margin-right:0!important}
body .mobile-bottom-nav.s3-dock.s3-dock-admin>div.s3-dock-scroll-l{padding-left:12px!important;padding-right:0!important;margin-left:0!important}
body .mobile-bottom-nav.s3-dock.s3-dock-admin>div.s3-dock-scroll>button{flex:0 0 34px!important;min-width:34px!important;max-width:34px!important;padding:0!important;justify-content:center!important}
body .mobile-bottom-nav.s3-dock.s3-dock-admin .s3-dock-scroll>button>span:not(.s3-tab-ico){display:none!important}
body .mobile-bottom-nav.s3-dock.s3-dock-admin .s3-dock-scroll>button>span.s3-tab-ico{height:auto!important;margin:0!important}
body .mobile-bottom-nav.s3-dock.s3-dock-admin>div.s3-dock-scroll>button svg{width:22px!important;height:22px!important}
/* local: admin 6 icons, wider spacing */
body .mobile-bottom-nav.s3-dock.s3-dock-admin>div.s3-dock-scroll>button{flex:0 0 40px!important;min-width:40px!important;max-width:40px!important}
body .mobile-bottom-nav.s3-dock.s3-dock-admin>div.s3-dock-scroll>button svg{width:24px!important;height:24px!important}
"""

css = CSS.read_text(encoding='utf-8')
marker = '/* ===== 477:'
i = css.find(marker)
if i != -1:
    j = css.find('/* ===== ', i + len(marker))
    css = css[:i] + (css[j:] if j != -1 else '')
css = css.rstrip() + '\n' + BLOCK
CSS.write_text(css, encoding='utf-8')
print('477: dock css applied')

src = APP.read_text(encoding='utf-8')

old_label = "['inventory','المنتجات والمخزون',Package]"
new_label = "['inventory','المخزون',Package]"
if old_label in src:
    src = src.replace(old_label, new_label, 1)
    print('477: merchant label ok')
else:
    print('477: merchant label anchor missing')

old_admin = ("{role==='admin'?<><div className=\"s3-dock-scroll\">{rest.map(one)}</div>"
             "<span className=\"s3-dock-pin\">{prim}</span></>:")
new_admin = ("{role==='admin'?(()=>{const adm:any[]=rest.filter(([id]:any)=>id!=='complaints');"
             "const ah=Math.ceil(adm.length/2);return <><div className=\"s3-dock-scroll s3-dock-scroll-r\">"
             "{adm.slice(0,ah).map(one)}</div><span className=\"s3-dock-pin\">{prim}</span>"
             "<div className=\"s3-dock-scroll s3-dock-scroll-l\">{adm.slice(ah).map(one)}</div></>})():")
if old_admin in src:
    src = src.replace(old_admin, new_admin, 1)
    print('477: admin row split ok')
else:
    print('477: admin row anchor missing')

APP.write_text(src, encoding='utf-8')
