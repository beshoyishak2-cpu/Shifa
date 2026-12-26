#!/usr/bin/env python3
"""Build 406 - the availability switch is drawn with explicit inline geometry so
nothing in dark mode can turn it into a blob, and every number on the merged
menu uses Arabic-Indic digits."""
import pathlib, sys

APP = pathlib.Path('src/App.tsx')
BLOCK_START = "{role==='merchant'&&tab==='inventory'&&"
BLOCK_END = '<details className="s3mm-adv">'

OLD_SW = """<button type="button" className={'s3mm-sw'+(p.available!==false?' on':'')} aria-label={p.available!==false?'إيقاف المنتج':'إتاحة المنتج'} onClick={()=>void runAct(()=>toggleServerProduct(p))}><i/></button>"""
NEW_SW = """<span role="switch" aria-checked={p.available!==false} aria-label={p.available!==false?'إيقاف المنتج':'إتاحة المنتج'} onClick={()=>void runAct(()=>toggleServerProduct(p))} style={{width:46,height:26,minWidth:46,borderRadius:999,background:(p.available!==false?(sareeIsDark()?'#FF7B1C':'#0A2550'):(sareeIsDark()?'#2A4370':'#CBD5E1')),position:'relative',display:'inline-block',flex:'none',cursor:'pointer',transition:'background .16s'}}><i style={{position:'absolute',top:3,left:(p.available!==false?23:3),width:20,height:20,borderRadius:'50%',background:(p.available!==false?(sareeIsDark()?'#0A2550':'#fff'):'#fff'),boxShadow:'0 1px 3px rgba(3,12,30,.35)',transition:'left .16s'}}/></span>"""

def main() -> int:
    s = APP.read_text(encoding='utf-8')
    i = s.find(BLOCK_START); j = s.find(BLOCK_END, i)
    if i == -1 or j == -1:
        print('block not found'); return 1
    blk = s[i:j]
    if 'role="switch"' in blk:
        print('already applied'); return 0
    n = blk.count(OLD_SW)
    if n != 2:
        print('switch count', n); return 1
    blk = blk.replace(OLD_SW, NEW_SW)
    # Arabic-Indic digits everywhere in this block
    blk = blk.replace('{sareeDigits(money(p.price))}', "{s3money(p.price)}")
    blk = blk.replace('{sareePlural(products.filter(p=>merchantIds.includes(p.storeId)).length)}',
                      '{s3ar(sareePlural(products.filter(p=>merchantIds.includes(p.storeId)).length))}')
    blk = blk.replace('{sareePlural(items.length)}', '{s3ar(sareePlural(items.length))}')
    blk = blk.replace('{sareePlural(__loose.length)}', '{s3ar(sareePlural(__loose.length))}')
    s = s[:i] + blk + s[j:]
    # helpers at module scope
    HELPER = ("const s3money=(n:number)=>new Intl.NumberFormat('ar-EG',{maximumFractionDigits:0}).format(Number(n)||0)+' ج.م';\n"
              "const s3ar=(v:string)=>String(v).replace(/[0-9]/g,d=>'٠١٢٣٤٥٦٧٨٩'[Number(d)]);\n"
              "const sareeIsDark=()=>{try{return !!document.querySelector('.app.dark,.dark')}catch(e){return false}};\n")
    if 'const s3ar=' not in s:
        s = s.replace('export default function App(){', HELPER + 'export default function App(){', 1)
    APP.write_text(s, encoding='utf-8')
    print('switch + arabic digits applied')
    return 0

sys.exit(main())
