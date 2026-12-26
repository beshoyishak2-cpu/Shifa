#!/usr/bin/env python3
"""Build 408 - the same colour map applied to the smoke-test expectations.
Five tests assert literal palette hexes; a colour pass must move those literals
with it or CI fails. Case of each match is preserved. Idempotent."""
import pathlib, re, sys
MAP = [
    ('#064072','#0A2550'),('#0B4F86','#0A2550'),('#042A4A','#0A2550'),('#031D33','#0A2550'),
    ('#042B4E','#06193A'),('#EF8843','#FF7B1C'),('#F29D65','#FF7B1C'),('#FDF1E8','#FFE7D2'),
    ('#5B6B7C','#7B8799'),('#A5AEB7','#A9BCD6'),
]
def main():
    total=0
    for f in sorted(pathlib.Path('tests').glob('*.test.cjs')):
        s=f.read_text(encoding='utf-8'); n=0
        for old,new in MAP:
            def rep(m):
                t=m.group(0)
                return new.lower() if t.islower() else new.upper()
            s,c=re.subn(re.escape(old),rep,s,flags=re.I)
            n+=c
        if n:
            f.write_text(s,encoding='utf-8'); total+=n; print(f'{n:4d} {f}')
    print('test-literal replacements:',total)
    return 0
sys.exit(main())
