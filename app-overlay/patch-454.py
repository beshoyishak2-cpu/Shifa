# -*- coding: utf-8 -*-
"""454: login 14dp margins + no scrollbar strip, admin-mode sheet visible on the dashboard,
white labels on the first-open buttons, courier card name keeps its width."""
from pathlib import Path

BLOCK = r"""/* ===== 454: login margins and strip, admin-mode sheet, first-open white labels, courier name ===== */
/* login: card full bleed, content on a 14dp line (42px at 3x), header stays full bleed */
html body .overlay.s3auth-overlay{display:flex!important;flex-direction:column!important;align-items:stretch!important;justify-content:flex-start!important;padding:0!important}
html body .overlay.s3auth-overlay .s3auth{width:100%!important;max-width:100%!important;min-width:0!important;flex:1 1 auto!important;margin:0!important;padding-left:0!important;padding-right:0!important;border-radius:0!important;box-sizing:border-box!important}
html body .overlay.s3auth-overlay .s3auth-head{width:100%!important;max-width:100%!important;margin-left:0!important;margin-right:0!important;box-sizing:border-box!important}
html body .overlay.s3auth-overlay .s3auth-body{padding-left:14px!important;padding-right:14px!important}
/* no scrollbar drawn over the login screen (RTL puts it on the left, over the button) */
html:has(.overlay.s3auth-overlay),body:has(.overlay.s3auth-overlay){scrollbar-width:none!important;-ms-overflow-style:none!important}
html:has(.overlay.s3auth-overlay)::-webkit-scrollbar,body:has(.overlay.s3auth-overlay)::-webkit-scrollbar{width:0!important;height:0!important;display:none!important;background:transparent!important}
body:has(.overlay.s3auth-overlay){overflow:hidden!important}
html body .overlay.s3auth-overlay .s3auth{scrollbar-width:none!important;-ms-overflow-style:none!important}
html body .overlay.s3auth-overlay .s3auth::-webkit-scrollbar{width:0!important;height:0!important;display:none!important;background:transparent!important}
/* admin dashboard hides .s3ops; keep the closed pill hidden but let the opened sheet show */
body.s3ah-on .s3ops:not(:has(section)){display:none!important}
body.s3ah-on .s3ops:has(section){display:flex!important;position:fixed!important;inset:0!important;z-index:2147483600!important}
/* the floating «الإدارة» pill: white label, and the list keeps clear of it */
html body .s3ops>button{color:#fff!important;background:#FF5A1F!important}
#root main{padding-bottom:calc(150px + env(safe-area-inset-bottom,0px))!important}
/* courier/user card: the name keeps its width, chips wrap under it instead of squeezing it */
html body .s3-uc-top{flex-wrap:wrap!important}
html body .s3-ut{flex:1 1 40%!important;min-width:0!important}
html body .s3-ut b{display:block!important;white-space:nowrap!important;overflow:hidden!important;text-overflow:ellipsis!important}
html body .s3-uc-top .s3-tag{flex:none!important}
/* first-open flow: white labels on the orange buttons */
html body .s3-intro-cta,html body .s3-intro-next,html body .s3-notif-ask-yes{color:#fff!important}
"""

ROOT = Path(__file__).resolve().parent.parent
CSS = ROOT / 'src' / 'style.css'

css = CSS.read_text(encoding='utf-8')
marker = '/* ===== 454:'
i = css.find(marker)
if i != -1:
    j = css.find('/* ===== ', i + len(marker))
    css = css[:i] + (css[j:] if j != -1 else '')
css = css.rstrip() + '\n' + BLOCK
CSS.write_text(css, encoding='utf-8')
print('454: login margins/strip, admin-mode sheet, first-open white labels, courier name')
