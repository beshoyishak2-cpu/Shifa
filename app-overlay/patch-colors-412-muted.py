#!/usr/bin/env python3
"""Build 412 - the weak secondary grey becomes the theme-aware muted token.

#8A97A4 (2.98:1 on white) and #7C8894 (3.62:1) are replaced by var(--muted):
light #6A7484 (4.73:1), dark #A9BCD6 (8.98:1). Colour values only."""
import pathlib, re, sys

OLD = ['#8A97A4', '#7C8894']
NEW = 'var(--muted)'

def files():
    out = [pathlib.Path('src/style.css')]
    for f in list(pathlib.Path('src').rglob('*.ts')) + list(pathlib.Path('src').rglob('*.tsx')):
        out.append(f)
    return out

def main() -> int:
    total = 0
    for f in files():
        s = f.read_text(encoding='utf-8')
        n = 0
        for old in OLD:
            n += len(re.findall(re.escape(old), s, flags=re.I))
            s = re.sub(re.escape(old), NEW, s, flags=re.I)
        if n:
            f.write_text(s, encoding='utf-8')
            total += n
            print(f'{n:4d} {f}')
    print('muted token replacements:', total)
    return 0

if __name__ == '__main__':
    sys.exit(main())
