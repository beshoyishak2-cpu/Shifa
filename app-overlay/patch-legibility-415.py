#!/usr/bin/env python3
"""Build 415 - legibility pass. Colour and tone only: no layout, no font sizes,
no wording, no features.

Measured failures (computed colour against the real background) across the four
roles, light and dark. Two muted greys were the main offenders: #7B8799 and
#6A7484 fell to 3.2-4.4:1, and #A9BCD6 placeholders sat at 1.8:1 on the light
search field. Everything is folded into one small token set so the app stays
consistent instead of collecting one-off darker greys.

Tokens (light on #FFFFFF / #F5F7FA):
  primary #0A2550 13.2 / 12.2   secondary #495663 7.6 / 7.0
  tertiary #5B6B7C 5.47 / 5.10  placeholder #5B6B7C 5.47 / 5.10
  red #B3261E 6.54   green #0B5C2C 7.38 (on #EAF7F0)   amber #8A5410 5.25 (on #FFE7D2)
Tokens (dark on #06193A / #0A2550):
  primary #F5F7FA 13.2 / 12.2   secondary #C2CBD4 9.6 / 8.9
  tertiary #8FA3B4 6.68 / 5.79  placeholder #8FA3B4 6.68 / 5.79
  red #FF9A93 7.39   green #7BD8A3 8.75
On orange #FF7B1C: navy #0A2550 = 5.81 (white was 2.59).
Idempotent.
"""
import pathlib, sys

CSS = pathlib.Path('src/style.css')

MAP = [
    # the two faint muted greys -> the tertiary token (light mode text)
    ('#7B8799', '#5B6B7C'),
    ('#6A7484', '#5B6B7C'),
]

BLOCK = '''/* ===== build 415: legibility tokens (colour only) ===== */
:root{--sx1:#0A2550;--sx2:#495663;--sx3:#5B6B7C;--sx4:#5B6B7C;--sx-red:#B3261E;--sx-green:#0B5C2C;--sx-amber:#8A5410;--sx-on-orange:#0A2550}
.app.dark{--sx1:#F5F7FA;--sx2:#C2CBD4;--sx3:#8FA3B4;--sx4:#8FA3B4;--sx-red:#FF9A93;--sx-green:#7BD8A3;--sx-amber:#FFC98A;--sx-on-orange:#0A2550}
input::placeholder,textarea::placeholder{color:var(--sx4)!important;opacity:1!important}
.app.dark input::placeholder,.app.dark textarea::placeholder{color:var(--sx4)!important;opacity:1!important}
/* light surfaces (chips/tags) keep the light tokens in both modes */
.s3-tag,.s3ah-chip,.s3ah-d.flat,.s3-rev-ph,.store-hours,.s3mm-count{color:#5B6B7C!important}
.s3-tag.wait{color:#8A5410!important}
.s3ah-chip.c{color:#B3261E!important}
.s3ah-chip.d{color:#0B5C2C!important}
.store-badge.is-new{color:#1E5AA8!important}
.store-badge.is-offer{color:#8A4A0C!important}
/* dark surfaces */
.app.dark .s3-ph,.app.dark .s3-rev-role,.app.dark .s3city-meta,.app.dark .s3-uaf-ic,.app.dark .saree-report-chips button,.app.dark .saree-cart-empty b,.app.dark .s3mm-count,.app.dark .store-hours,.app.dark .s3ah-d.flat,.app.dark .saree-ad-main small{color:var(--sx3)!important}
.s3-ph,.s3-rev-role,.s3city-meta,.s3-uaf-ic,.saree-report-chips button,.s3-doc-tx,.saree-add-item-text,.saree-cart-empty b{color:var(--sx3)!important}
.app.dark .s3ah-more,.app.dark .s3wrk-h,.app.dark .s3-av{color:var(--sx1)!important}
.app.dark .store-badge.is-new{color:#A9BCD6!important}
.app.dark .store-badge.is-offer{color:#FFC98A!important}
/* on orange */
.saree-cart-empty-btn{color:#FFFFFF!important}
.saree-cart-empty-btn.food{color:var(--sx-on-orange)!important}
.saree-report-chips button.on{color:#0A2550!important}
.app.dark .saree-report-chips button.on{color:#0A2550!important}
.toast{background:#B3261E!important}
.app.dark .mobile-bottom-nav button,.app.dark aside .nav{color:var(--sx1)!important}
.app.dark .mobile-bottom-nav button.active,.app.dark .mobile-bottom-nav button.on,.app.dark aside .nav.active{color:#FF7B1C!important}
.s3ah-ic,.s3-uaf-btn small{color:#A44A00!important}
/* status */
.s3-rev-miss{color:#B3261E!important}
.app.dark .s3-rev-miss,.app.dark .s3-uc-danger-btn,.app.dark .outline.full{color:var(--sx-red)!important}
.app.dark .s3-rev-ok{color:var(--sx-green)!important}
.saree-bell-dot{background:#B3261E!important}
.app.dark .saree-bell-dot{background:#B3261E!important}
/* ===== end build 415 ===== */
'''

TSMAP = [
    ("color:'#7B8799'", "color:'var(--sx3)'"),
    ("color:'#7b8799'", "color:'var(--sx3)'"),
    ("color:'#6A7484'", "color:'var(--sx3)'"),
    ("color:'#D24A43'", "color:'var(--sx-red)'"),
    ("color:'#d24a43'", "color:'var(--sx-red)'"),
    ("color:'#a42b2b'", "color:'var(--sx-red)'"),
    ("color:'#B4432B'", "color:'var(--sx-red)'"),
    ("color:'#B45309'", "color:'var(--sx-amber)'"),
    ("color:'#8A4B12'", "color:'var(--sx-amber)'"),
]

def ts_pass() -> int:
    n = 0
    app = pathlib.Path('src/App.tsx')
    if app.exists():
        t = app.read_text(encoding='utf-8')
        t2 = t.replace("color:'var(--sx1)'", "color:'#0A2550'")
        if t2 != t:
            app.write_text(t2, encoding='utf-8')
            n += t.count("color:'var(--sx1)'")
    for f in list(pathlib.Path('src').rglob('*.tsx')) + list(pathlib.Path('src').rglob('*.ts')):
        t = f.read_text(encoding='utf-8'); o = t
        for a, b in TSMAP:
            n += t.count(a); t = t.replace(a, b)
        if t != o:
            f.write_text(t, encoding='utf-8')
    print('inline colour tokens:', n)
    return n

def main() -> int:
    ts_pass()
    s = CSS.read_text(encoding='utf-8')
    start = s.find('/* ===== build 415')
    end = s.find('/* ===== end build 415 ===== */')
    if start != -1:
        s = s[:start] + (s[end + len('/* ===== end build 415 ===== */'):] if end != -1 else '')
    n = 0
    for old, new in MAP:
        for v in {old, old.lower(), old.upper()}:
            if v in s:
                n += s.count(v)
                s = s.replace(v, new)
    if not s.endswith('\n'):
        s += '\n'
    CSS.write_text(s + BLOCK, encoding='utf-8')
    print('muted hex replaced:', n, '| block written')
    return 0

if __name__ == '__main__':
    sys.exit(main())
