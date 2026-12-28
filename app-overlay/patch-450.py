# -*- coding: utf-8 -*-
"""450: wave bottom bar - floating pill with a notch, cart in the notch, 5 slots, light and dark.
Removes the old 441 block only; every later block (442 login header, 443 intro slides) stays.
"""
from pathlib import Path

BLOCK = r"""/* ===== 450: wave bottom bar (floating pill, cart in the notch) ===== */
body .mobile-bottom-nav:not(.saree-role-nav){height:76px!important;min-height:76px!important;max-height:76px!important;padding:10px!important;background:transparent!important;border:0!important;border-top:0!important;border-radius:0!important;box-shadow:none!important;overflow:visible!important;filter:none!important}
body .mobile-bottom-nav:not(.saree-role-nav)::before{content:"";position:absolute;left:0;right:0;top:-14px;bottom:0;background:#fff;-webkit-mask-image:url("data:image/svg+xml;base64,PHN2ZyB4bWxucz0naHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmcnIHZpZXdCb3g9JzAgMCAzNzQgOTAnIHByZXNlcnZlQXNwZWN0UmF0aW89J25vbmUnPjxwYXRoIGQ9J00wIDUyLjAgQTM4LjAgMzguMCAwIDAgMSAzOC4wIDE0IEwxMzAuNSAxNCBMMTMwLjUwIDE0LjAwIEwxMzUuMjEgMTMuNzYgTDEzOS45MiAxMy4wNiBMMTQ0LjYyIDExLjk1IEwxNDkuMzMgMTAuNTAgTDE1NC4wNCA4LjgxIEwxNTguNzUgNy4wMCBMMTYzLjQ2IDUuMTkgTDE2OC4xNyAzLjUwIEwxNzIuODggMi4wNSBMMTc3LjU4IDAuOTQgTDE4Mi4yOSAwLjI0IEwxODcuMDAgMC4wMCBMMTkxLjcxIDAuMjQgTDE5Ni40MiAwLjk0IEwyMDEuMTIgMi4wNSBMMjA1LjgzIDMuNTAgTDIxMC41NCA1LjE5IEwyMTUuMjUgNy4wMCBMMjE5Ljk2IDguODEgTDIyNC42NyAxMC41MCBMMjI5LjM4IDExLjk1IEwyMzQuMDggMTMuMDYgTDIzOC43OSAxMy43NiBMMjQzLjUwIDE0LjAwIEwzMzYuMCAxNCBBMzguMCAzOC4wIDAgMCAxIDM3NCA1Mi4wIEwzNzQgNTIuMCBBMzguMCAzOC4wIDAgMCAxIDMzNi4wIDkwIEwzOC4wIDkwIEEzOC4wIDM4LjAgMCAwIDEgMCA1Mi4wIFonLz48L3N2Zz4=");mask-image:url("data:image/svg+xml;base64,PHN2ZyB4bWxucz0naHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmcnIHZpZXdCb3g9JzAgMCAzNzQgOTAnIHByZXNlcnZlQXNwZWN0UmF0aW89J25vbmUnPjxwYXRoIGQ9J00wIDUyLjAgQTM4LjAgMzguMCAwIDAgMSAzOC4wIDE0IEwxMzAuNSAxNCBMMTMwLjUwIDE0LjAwIEwxMzUuMjEgMTMuNzYgTDEzOS45MiAxMy4wNiBMMTQ0LjYyIDExLjk1IEwxNDkuMzMgMTAuNTAgTDE1NC4wNCA4LjgxIEwxNTguNzUgNy4wMCBMMTYzLjQ2IDUuMTkgTDE2OC4xNyAzLjUwIEwxNzIuODggMi4wNSBMMTc3LjU4IDAuOTQgTDE4Mi4yOSAwLjI0IEwxODcuMDAgMC4wMCBMMTkxLjcxIDAuMjQgTDE5Ni40MiAwLjk0IEwyMDEuMTIgMi4wNSBMMjA1LjgzIDMuNTAgTDIxMC41NCA1LjE5IEwyMTUuMjUgNy4wMCBMMjE5Ljk2IDguODEgTDIyNC42NyAxMC41MCBMMjI5LjM4IDExLjk1IEwyMzQuMDggMTMuMDYgTDIzOC43OSAxMy43NiBMMjQzLjUwIDE0LjAwIEwzMzYuMCAxNCBBMzguMCAzOC4wIDAgMCAxIDM3NCA1Mi4wIEwzNzQgNTIuMCBBMzguMCAzOC4wIDAgMCAxIDMzNi4wIDkwIEwzOC4wIDkwIEEzOC4wIDM4LjAgMCAwIDEgMCA1Mi4wIFonLz48L3N2Zz4=");-webkit-mask-size:100% 100%;mask-size:100% 100%;-webkit-mask-repeat:no-repeat;mask-repeat:no-repeat;-webkit-mask-position:center bottom;mask-position:center bottom;filter:drop-shadow(0 1px 2px rgba(15,23,42,.06)) drop-shadow(0 6px 16px rgba(15,23,42,.13)) drop-shadow(0 14px 34px rgba(15,23,42,.10));pointer-events:none;z-index:0}
body .mobile-bottom-nav:not(.saree-role-nav) button{position:relative!important;display:flex!important;flex-direction:column!important;align-items:center!important;justify-content:flex-start!important;gap:3px!important;height:56px!important;min-height:56px!important;max-height:56px!important;padding:9px 2px 0!important;margin:0!important;background:0 0!important;border:0!important;box-shadow:none!important;border-radius:14px!important;overflow:visible!important}
body .mobile-bottom-nav:not(.saree-role-nav) button .s3-tab-ico{display:flex!important;align-items:center!important;justify-content:center!important;width:21px!important;height:21px!important;margin:0!important;padding:0!important;background:0 0!important;box-shadow:none!important;border-radius:0!important}
body .mobile-bottom-nav:not(.saree-role-nav) button svg{width:21px!important;height:21px!important;margin:0!important;padding:0!important;background:0 0!important;box-shadow:none!important;border-radius:0!important;color:#8fa0b4!important;stroke:currentColor!important}
body .mobile-bottom-nav:not(.saree-role-nav) button>span:not(.nav-cart-wrap){display:block!important;margin:0!important;padding:0!important;font-size:9.5px!important;line-height:1!important;color:#8fa0b4!important;font-weight:700!important;text-align:center!important;white-space:nowrap!important}
body .mobile-bottom-nav:not(.saree-role-nav) button.active>span:not(.nav-cart-wrap){color:#0f172a!important;font-weight:800!important}
body .mobile-bottom-nav:not(.saree-role-nav) button.active svg{color:#0f172a!important;background:0 0!important;padding:0!important;margin:0!important;border-radius:0!important;box-shadow:none!important}
body .mobile-bottom-nav:not(.saree-role-nav) button.active::before{display:none!important;background:0 0!important;box-shadow:none!important}
body .mobile-bottom-nav:not(.saree-role-nav) button.active::after{content:none!important}
body .mobile-bottom-nav:not(.saree-role-nav) button.active{background-image:radial-gradient(circle at 50% calc(100% - 5px),#FF5A1F 0 2.4px,rgba(0,0,0,0) 2.6px)!important;background-repeat:no-repeat!important;background-position:center!important}
body .mobile-bottom-nav:not(.saree-role-nav) button:nth-child(3) .nav-cart-wrap{position:absolute!important;top:1px!important;left:50%!important;transform:translateX(-50%)!important;width:54px!important;height:54px!important;border-radius:50%!important;background:#FF5A1F!important;color:#fff!important;display:grid!important;place-items:center!important;margin:0!important;box-shadow:0 8px 20px rgba(255,90,31,.35)!important}
body .mobile-bottom-nav:not(.saree-role-nav) button:nth-child(3) .nav-cart-wrap svg{width:24px!important;height:24px!important;color:#fff!important;stroke:#fff!important;background:0 0!important;padding:0!important}
body .mobile-bottom-nav:not(.saree-role-nav) button:nth-child(3)>span:not(.nav-cart-wrap){display:none!important}
body .mobile-bottom-nav:not(.saree-role-nav) button:nth-child(3){justify-content:center!important}
body .mobile-bottom-nav:not(.saree-role-nav) .saree-nav-count{border-color:#fff!important;top:-5px!important;right:-6px!important;background:#FF5A1F!important;color:#0f172a!important}
body:has(.mobile-bottom-nav) #root .app{padding-bottom:calc(132px + env(safe-area-inset-bottom,0px))!important}
/* dark */
body .mobile-bottom-nav.dark:not(.saree-role-nav)::before{background:#131c2e;filter:drop-shadow(0 6px 14px rgba(0,0,0,.55))}
body .mobile-bottom-nav.dark:not(.saree-role-nav) button svg{color:#8ea4bd!important}
body .mobile-bottom-nav.dark:not(.saree-role-nav) button>span:not(.nav-cart-wrap){color:#8ea4bd!important}
body .mobile-bottom-nav.dark:not(.saree-role-nav) button.active svg{color:#FF5A1F!important;background:0 0!important;padding:0!important;margin:0!important;border-radius:0!important;box-shadow:none!important}
body .mobile-bottom-nav.dark:not(.saree-role-nav) button.active>span:not(.nav-cart-wrap){color:#FF5A1F!important}
body .mobile-bottom-nav.dark:not(.saree-role-nav) button.active{background-image:radial-gradient(circle at 50% calc(100% - 5px),#FF5A1F 0 2.4px,rgba(0,0,0,0) 2.6px)!important}
body .mobile-bottom-nav.dark:not(.saree-role-nav) button:nth-child(3) .nav-cart-wrap{background:#131c2e!important;box-shadow:inset 0 0 0 2px #FF5A1F,0 0 22px rgba(255,90,31,.35)!important}
body .mobile-bottom-nav.dark:not(.saree-role-nav) button:nth-child(3) .nav-cart-wrap svg{color:#FF5A1F!important;stroke:#FF5A1F!important}
body .mobile-bottom-nav.dark:not(.saree-role-nav) .saree-nav-count{border-color:#131c2e!important}
"""

ROOT = Path(__file__).resolve().parent.parent
CSS = ROOT / 'src' / 'style.css'

TAGS = ('441', '442', '443', '450', '451')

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
css = _strip(css, '441', TAGS)
css = _strip(css, '450', TAGS)
css = css.rstrip() + '\n' + BLOCK
CSS.write_text(css, encoding='utf-8')
print('450: wave bottom bar added, 441 block removed')
