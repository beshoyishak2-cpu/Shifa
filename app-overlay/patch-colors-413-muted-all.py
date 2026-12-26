#!/usr/bin/env python3
"""Build 413 - every small secondary grey in the app moves to the muted token.

Values below 4.5:1 on white become var(--muted): light #6A7484 (4.73:1),
dark #8FA3B4 (6.68:1). Status colours (red/green/amber), decorative icons and
deliberate disabled states are NOT touched. Colour values only."""
import pathlib, re, sys

GREYS = ['#B7CBDA', '#AEB6BE', '#9FB6C9', '#9AA7B4', '#9AA7B3', '#9AA6B2',
         '#8FA0B0', '#8C99A6', '#8A97A6', '#8A96A3', '#8A94A0', '#7A8899',
         '#7A8794', '#6B7A88']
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
        for old in GREYS:
            n += len(re.findall(re.escape(old), s, flags=re.I))
            s = re.sub(re.escape(old), NEW, s, flags=re.I)
        if n:
            f.write_text(s, encoding='utf-8')
            total += n
            print(f'{n:4d} {f}')
    print('secondary greys moved to the token:', total)
    return 0

if __name__ == '__main__':
    sys.exit(main())
