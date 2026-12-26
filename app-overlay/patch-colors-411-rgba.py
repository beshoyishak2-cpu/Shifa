#!/usr/bin/env python3
"""Build 411 - the same palette applied to rgba() triples.

The hex pass cannot see colours written as rgba(r,g,b,a); Vite minifies those to
8-digit hex in the bundle, so they shipped as the old orange in shadows and
glows. This pass moves them to the approved palette. Colour values only."""
import pathlib, re, sys

TRIPLES = [
    ('239,136,67',  '255,123,28'),   # #EF8843 -> #FF7B1C
    ('242,157,101', '255,123,28'),   # #F29D65 -> #FF7B1C
    ('6,64,114',    '10,37,80'),     # #064072 -> #0A2550
    ('4,42,74',     '10,37,80'),     # #042A4A -> #0A2550
    ('3,29,51',     '10,37,80'),     # #031D33 -> #0A2550
    ('4,43,78',     '6,25,58'),      # #042B4E -> #06193A
    ('11,53,85',    '6,25,58'),      # #0B3555 -> #06193A
    ('165,174,183', '169,188,214'),  # #A5AEB7 -> #A9BCD6
]

def files():
    out = [pathlib.Path('src/style.css')]
    for f in list(pathlib.Path('src').rglob('*.ts')) + list(pathlib.Path('src').rglob('*.tsx')):
        if f.name == 'sareeMap.ts':
            continue
        out.append(f)
    return out

ENCODED = [
    ('%23EF8843', '%23FF7B1C'),
    ('%23ef8843', '%23FF7B1C'),
    ('%23064072', '%230A2550'),
    ('%23042A4A', '%230A2550'),
    ('%23031D33', '%230A2550'),
]

def main() -> int:
    total = 0
    for f in files():
        s = f.read_text(encoding='utf-8')
        n = 0
        for old, new in TRIPLES:
            pat = r'rgba\(\s*' + old.replace(',', r'\s*,\s*') + r'\s*,'
            s2, c = re.subn(pat, 'rgba(' + new + ',', s)
            n += c
            s = s2
        for old, new in ENCODED:
            c = s.count(old)
            if c:
                s = s.replace(old, new)
                n += c
        if n:
            f.write_text(s, encoding='utf-8')
            total += n
            print(f'{n:4d} {f}')
    print('rgba triples moved:', total)
    return 0

if __name__ == '__main__':
    sys.exit(main())
