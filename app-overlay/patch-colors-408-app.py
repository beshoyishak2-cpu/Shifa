#!/usr/bin/env python3
"""Build 408 - colour pass only, app code (TS/TSX), brand SVGs, capacitor config.
Same palette as the CSS pass (407). Colour values only. Idempotent.
Held: sareeMap.ts (pin/cartography), green/red/amber status colours, #fff/#000,
google/facebook brand marks."""
import pathlib, re, sys

MAP = [
    ('#064072', '#0A2550'), ('#0B4F86', '#0A2550'), ('#0A3A63', '#0A2550'),
    ('#0A3555', '#0A2550'), ('#0F3D5F', '#0A2550'), ('#0A3A5F', '#0A2550'),
    ('#042A4A', '#0A2550'), ('#031D33', '#0A2550'), ('#062A47', '#0A2550'),
    ('#042B4E', '#06193A'), ('#0B3555', '#06193A'), ('#0B2A44', '#06193A'),
    ('#EF8843', '#FF7B1C'), ('#F29D65', '#FF7B1C'), ('#F19456', '#FF7B1C'),
    ('#EF9638', '#FF7B1C'),
    ('#F9B27A', '#FFAE73'), ('#F7A163', '#FF9A4D'), ('#F3A978', '#FFAE73'),
    ('#FFC08A', '#FFC79E'), ('#DB6F26', '#E5670A'), ('#D9702A', '#E5670A'),
    ('#FDF1E8', '#FFE7D2'), ('#FEF8F4', '#FFF4EC'), ('#FFF6EE', '#FFF4EC'),
    ('#F6DFCD', '#FFE7D2'), ('#F0DFD0', '#FFE7D2'), ('#F5D3B3', '#FFD8B5'),
    ('#5B6B7C', '#7B8799'), ('#A5AEB7', '#A9BCD6'), ('#84909D', '#7B8799'),
    ('#BFD6EA', '#A9BCD6'), ('#CBDDEA', '#A9BCD6'), ('#A8C6DC', '#A9BCD6'),
]
SKIP_FILES = {'src/sareeMap.ts'}
TARGETS = ['src', 'public/brand', 'capacitor.config.ts']

def files():
    out = []
    for t in TARGETS:
        p = pathlib.Path(t)
        if p.is_file():
            out.append(p)
        else:
            for f in sorted(p.rglob('*')):
                if f.is_file() and f.suffix in ('.ts', '.tsx', '.svg'):
                    out.append(f)
    return [f for f in out if str(f) not in SKIP_FILES]

def main() -> int:
    total = 0; per = []
    for f in files():
        s = f.read_text(encoding='utf-8'); n = 0
        for old, new in MAP:
            c = len(re.findall(re.escape(old), s, flags=re.I))
            if c:
                n += c
                s = re.sub(re.escape(old), new, s, flags=re.I)
        if n:
            f.write_text(s, encoding='utf-8'); per.append((n, str(f))); total += n
    per.sort(reverse=True)
    print('files changed:', len(per), 'replacements:', total)
    for n, f in per: print(f'{n:4d} {f}')
    left = {}
    for f in files():
        s = f.read_text(encoding='utf-8')
        for old, _ in MAP:
            c = len(re.findall(re.escape(old), s, flags=re.I))
            if c: left[old] = left.get(old, 0) + c
    print('old hex still present:', left)
    return 0

if __name__ == '__main__':
    sys.exit(main())
