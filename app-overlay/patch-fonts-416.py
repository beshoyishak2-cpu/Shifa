#!/usr/bin/env python3
"""Build 416 - Cairo is bundled with the app, no network needed.

The stylesheet already declares @font-face for /fonts/cairo-arabic.woff2 and
/fonts/cairo-latin.woff2, but those files were never in the bundle: both 407
and 408 returned 404 for them, so every glyph came from Google Fonts over the
network. On a slow or blocked connection Android falls back to the system
Arabic font, which is narrower and looks smaller at the same px size.

This drops the Google Fonts stylesheet so nothing about typography depends on
the network. The font files themselves are committed under public/fonts/.
Idempotent.
"""
import pathlib, re, sys

HTML = pathlib.Path('index.html')

def main() -> int:
    s = HTML.read_text(encoding='utf-8')
    o = s
    s = re.sub(r'\s*<link[^>]*fonts\.googleapis\.com[^>]*>\s*', '\n', s)
    s = re.sub(r'\s*<link[^>]*fonts\.gstatic\.com[^>]*>\s*', '\n', s)
    s = re.sub(r'\n{3,}', '\n', s)
    if s != o:
        HTML.write_text(s, encoding='utf-8')
        print('google fonts link removed')
    else:
        print('google fonts link already absent')
    fonts = list(pathlib.Path('public/fonts').glob('*.woff2'))
    print('bundled font files:', [f.name for f in fonts])
    if not fonts:
        raise SystemExit('public/fonts is empty - the @font-face urls would 404 again')
    return 0

if __name__ == '__main__':
    sys.exit(main())
