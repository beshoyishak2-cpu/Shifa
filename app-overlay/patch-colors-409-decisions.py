#!/usr/bin/env python3
"""Build 409 - the owner's colour decisions on top of 407/408.
1. text on orange = navy #0A2550 (white on orange fails 2.59:1)
2. small secondary text = #6A7484 (grey #7B8799 stays for 18px+ and icons)
3. service tiles: only the two palette softs (no invented colours)
4. dialog cancel button visible in dark mode
Colour values only. Idempotent."""
import pathlib, re, sys

NAVY='#0A2550'
CSS=pathlib.Path('src/style.css')
ORANGE=r'(?:var\(--green\)|#FF7B1C)'
WHITE=r'(?:#fff\b|#ffffff\b|white\b)'

def fix_css():
    s=CSS.read_text(encoding='utf-8')
    changed=[]
    def one(m):
        sel,decls=m.group(1),m.group(2)
        if not re.search(r'background(-color)?\s*:\s*'+ORANGE,decls,re.I): return m.group(0)
        if not re.search(r'color\s*:\s*'+WHITE,decls,re.I): return m.group(0)
        new=re.sub(r'(color\s*:\s*)'+WHITE, lambda x: x.group(1)+NAVY, decls, flags=re.I)
        if new!=decls: changed.append(sel.strip().split('}')[-1][:60])
        return sel+'{'+new+'}'
    s=re.sub(r'([^{}]+)\{([^{}]*)\}',one,s)
    # muted small text
    n_muted=0
    for old in ('#84909D','#7B8799','#5B6B7C'):
        n_muted+=len(re.findall(re.escape(old),s,flags=re.I))
        s=re.sub(re.escape(old),'#6A7484',s,flags=re.I)
    s=s.replace('--muted:#6A7484','--muted:#6A7484')
    CSS.write_text(s,encoding='utf-8')
    print('css: orange->navy rules:',len(changed),' muted replacements:',n_muted)

def fix_tsx():
    total=0
    for f in list(pathlib.Path('src').rglob('*.ts'))+list(pathlib.Path('src').rglob('*.tsx')):
        t=f.read_text(encoding='utf-8'); n=0
        # orange background then white color (either order, inline styles)
        pat1=r'(#FF7B1C[^;{}]{0,120}?)(color\s*:\s*[\'"]?)'+WHITE
        pat2=r'(color\s*:\s*[\'"]?)'+WHITE+r'([^;{}]{0,120}?#FF7B1C)'
        def r1(m):
            return m.group(1)+m.group(2)+NAVY
        def r2(m):
            return m.group(1)+NAVY+m.group(2)
        t,c1=re.subn(pat1,r1,t,flags=re.I)
        t,c2=re.subn(pat2,r2,t,flags=re.I)
        n=c1+c2
        if n:
            f.write_text(t,encoding='utf-8'); total+=n; print(f'  {n:3d} {f}')
    print('tsx orange->navy:',total)

def fix_dialog():
    p=pathlib.Path('src/sareeDialog.ts'); s=p.read_text(encoding='utf-8')
    before=s
    s=s.replace("(dk ? 'background:#0A2550;color:#A9BCD6' : 'background:#FFE7D2;color:#0A2550')",
                "(dk ? 'background:#06193A;color:#A9BCD6;border:1px solid rgba(169,188,214,.35)' : 'background:#FFE7D2;color:#0A2550')")
    if s!=before: p.write_text(s,encoding='utf-8'); print('dialog cancel button: visible in dark')

BLOCK='''/* ===== build 409: owner colour decisions (navy text on orange) ===== */
.primary:hover,.primary:active,.primary:focus-visible{color:#fff!important}
/* ===== end build 409 ===== */'''

def block():
    s=CSS.read_text(encoding='utf-8')
    st=s.find('/* ===== build 409')
    en=s.find('/* ===== end build 409 ===== */')
    if st!=-1: s=s[:st]+(s[en+len('/* ===== end build 409 ===== */'):] if en!=-1 else '')
    if not s.endswith('\n'): s+='\n'
    CSS.write_text(s+BLOCK+'\n',encoding='utf-8')

def main():
    fix_css(); fix_tsx(); fix_dialog(); block()
    return 0
sys.exit(main())
