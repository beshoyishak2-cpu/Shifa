#!/usr/bin/env python3
"""Build 414 - the customer home goes back to the build 398 shape, new palette only.

Approved preview: the home keeps 398's structure exactly (flat top, banner card
lighter than the page with its own shadow, emoji category tiles, same spacing).
The only change is the colour values. Colours only: no geometry, no icons, no
new components. Scoped to the customer home screen; every other screen is
untouched. Idempotent.
"""
import pathlib, sys

CSS = pathlib.Path('src/style.css')

BLOCK = '''/* ===== build 414: home = build 398 shape, new palette only ===== */
#root .app.dark:has(.saree-hero-carousel) header{background:#06193A!important;border-bottom-color:transparent!important}
#root .app.dark:has(.saree-hero-carousel) .s3-location-bar{background:transparent!important}
#root .app.dark .saree-home-promo{background:linear-gradient(115deg,#0A2550 0%,#06193A 100%)!important;box-shadow:0 10px 24px rgba(3,12,30,.45)!important}
/* ===== end build 414 ===== */
'''

def main() -> int:
    s = CSS.read_text(encoding='utf-8')
    start = s.find('/* ===== build 414')
    end = s.find('/* ===== end build 414 ===== */')
    if start != -1:
        s = s[:start] + (s[end + len('/* ===== end build 414 ===== */'):] if end != -1 else '')
    if not s.endswith('\n'):
        s += '\n'
    CSS.write_text(s + BLOCK, encoding='utf-8')
    print('build 414 block written')
    return 0

if __name__ == '__main__':
    sys.exit(main())
