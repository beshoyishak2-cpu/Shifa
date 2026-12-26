#!/usr/bin/env python3
"""Build 407 — colour pass only.

Every change is a colour value: hex replacements across src/style.css plus a
short override block. No layout, spacing, size, icon, hero art, nav or
component change. Idempotent.
"""
import pathlib, re, sys

ROOT = pathlib.Path('.')
CSS = ROOT / 'src/style.css'

MAP = [
    ('#EF8843', '#FF7B1C'),   # orange
    ('#0B4F86', '#0A2550'),   # navy accents
    ('#064072', '#0A2550'),   # navy accents (older)
    ('#042B4E', '#06193A'),   # deep banner navy
    ('#0B3555', '#06193A'),   # deep banner navy (dark)
    ('#031D33', '#0A2550'),   # ink
    ('#5B6B7C', '#7B8799'),   # muted
    ('#A8C6DC', '#A9BCD6'),   # banner light text
    ('#CBDDEA', '#A9BCD6'),   # banner light text
    ('#062A47', '#0A2550'),   # dark surface
    ('#042A4A', '#0A2550'),   # dark card / soft
    ('#FDF1E8', '#FFE7D2'),   # soft tint (light)
    ('#FEF8F4', '#FFF4EC'),   # soft tint (light, alt)
    ('#FFF6EE', '#FFF4EC'),   # soft tint (light, alt2)
    ('#F29D65', '#FF7B1C'),   # dark orange
    ('#F19456', '#FF7B1C'),   # dark orange
    ('#A5AEB7', '#A9BCD6'),   # dark muted
]

BLOCK = '''
/* ===== build 407: colour pass only (no geometry) ===== */
.saree-home-promo{background:linear-gradient(115deg,#06193A 0%,#0A2550 100%)!important}
#root .app.dark .saree-home-promo{background:linear-gradient(115deg,#03122B 0%,#06193A 100%)!important;border-color:#0A2550!important}
.saree-home-promo .saree-promo-eyebrow{color:#A9BCD6!important}
.saree-home-promo .saree-promo-copy small{color:#A9BCD6!important}
.saree-home-promo .saree-promo-chips span{border-color:rgba(255,255,255,.28)!important}
.service[data-service="restaurant"],.service[data-service="restaurant"] span,.service[data-service="home_kitchen"],.service[data-service="home_kitchen"] span,.service[data-service="vegetables"],.service[data-service="vegetables"] span,.service[data-service="errand"],.service[data-service="errand"] span{background:#FFE7D2}
.service[data-service="grocery"],.service[data-service="grocery"] span,.service[data-service="cafe"],.service[data-service="cafe"] span,.service[data-service="pharmacy"],.service[data-service="pharmacy"] span,.service[data-service="doctors"],.service[data-service="doctors"] span{background:#FFF4EC}
.store-card{box-shadow:0 2px 10px rgba(10,37,80,.10)!important}
body .mobile-bottom-nav{box-shadow:0 -6px 18px rgba(10,37,80,.16)!important}
.saree-cart-spin{border-color:#FFE3CC;border-top-color:#FF7B1C}
.saree-help-card{background:linear-gradient(135deg,#0A2550 0%,#06193A 100%)!important}
.saree-help-ico{background:#FF7B1C!important}
#root .app.dark{background:#06193A!important}
.app.dark{--soft:#0A2550}
#root .app.dark .store-card{background:#0A2550!important}
/* ===== end build 407 ===== */
'''


def main() -> int:
    s = CSS.read_text(encoding='utf-8')
    start = s.find('/* ===== build 407')
    end = s.find('/* ===== end build 407 ===== */')
    if start != -1:
        s = s[:start] + (s[end + len('/* ===== end build 407 ===== */'):] if end != -1 else '')
    n = 0
    for old, new in MAP:
        for variant in {old, old.lower(), old.upper()}:
            if variant in s:
                n += s.count(variant)
                s = s.replace(variant, new)
    if not s.endswith('\n'):
        s += '\n'
    s += BLOCK
    CSS.write_text(s, encoding='utf-8')
    print('hex replacements:', n)
    print('block appended')
    left = [h for h, _ in MAP if h.lower() in s.lower()]
    print('old hex still present:', left)
    return 0


if __name__ == '__main__':
    sys.exit(main())
