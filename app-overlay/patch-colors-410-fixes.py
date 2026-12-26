#!/usr/bin/env python3
"""Build 410 - three fixes asked for after the preview review. Colours only.
1. account help banner: drop the moving white sheen, keep it plain navy
2. avatar initial: navy on orange
3. cart count badge: navy on orange"""
import pathlib, sys
CSS = pathlib.Path('src/style.css')
BLOCK = '''/* ===== build 410: preview review fixes ===== */
.saree-help-card::after{display:none!important}
.saree-help-card{background:linear-gradient(135deg,#0A2550 0%,#06193A 100%)!important}
.saree-avatar{color:#0A2550!important}
.mobile-bottom-nav .saree-nav-count,.saree-nav-count,.nav-cart-badge{color:#0A2550!important}
/* ===== end build 410 ===== */'''
def main():
    s = CSS.read_text(encoding='utf-8')
    st = s.find('/* ===== build 410')
    en = s.find('/* ===== end build 410 ===== */')
    if st != -1:
        s = s[:st] + (s[en+len('/* ===== end build 410 ===== */'):] if en != -1 else '')
    if not s.endswith('\n'): s += '\n'
    CSS.write_text(s + BLOCK + '\n', encoding='utf-8')
    print('build 410 block written')
    return 0
sys.exit(main())
