#!/usr/bin/env python3
"""Build 404 - put the merged-menu state where the screen can see it, and show
products that have no section under «عام». Fixes the 402 patch's scope slip."""
import pathlib, re, sys

APP = pathlib.Path('src/App.tsx')

STATE_OLD = """const [openSection,setOpenSection]=useState<string|null>(null);
 const [newSectionOpen,setNewSectionOpen]=useState(false);
 const sareePlural=(n:number)=>{if(n===0)return 'مفيش منتجات';if(n===1)return 'منتج واحد';if(n===2)return 'منتجان';return sareeDigits(String(n))+(n<=10?' منتجات':' منتج');};
 """
CHAIN_OLD = "[sectionBusy,setSectionBusy]=useState(false)"
CHAIN_NEW = "[sectionBusy,setSectionBusy]=useState(false),[openSection,setOpenSection]=useState<string|null>(null),[newSectionOpen,setNewSectionOpen]=useState(false)"

HELPER = "const sareePlural=(n:number)=>{if(n===0)return 'مفيش منتجات';if(n===1)return 'منتج واحد';if(n===2)return 'منتجان';return sareeDigits(String(n))+(n<=10?' منتجات':' منتج');};\n"

SUB_OLD = "{sareeDigits(String(menuItems.length))} منتج"
SUB_NEW = "{sareePlural(products.filter(p=>merchantIds.includes(p.storeId)).length)}"

MAP_OLD = "{merchantSections.map(sec=>{const items=products.filter(p=>p.storeId===merchantIds[0]&&String(p.sectionId||'')===sec.id);const open=openSection===sec.id;"
MAP_NEW = "{(()=>{const __all=products.filter(p=>p.storeId===merchantIds[0]);const __nonEmpty=merchantSections.map(s2=>__all.some(p=>String(p.sectionId||'')===s2.id));const __first=__nonEmpty.indexOf(true);return merchantSections.map((sec,secIdx)=>{const items=__all.filter(p=>String(p.sectionId||'')===sec.id);const open=openSection===null?(secIdx===__first):openSection===sec.id;"

CLOSE_OLD = "   </div>;})}\n  {newSectionOpen?"
CLOSE_NEW = """   </div>;})})()}
  {(()=>{const __all=products.filter(p=>p.storeId===merchantIds[0]);const __loose=__all.filter(p=>!merchantSections.some(s2=>String(s2.id)===String(p.sectionId||'')));if(!__loose.length)return null;const __any=merchantSections.some(s2=>__all.some(p=>String(p.sectionId||'')===s2.id));const open=openSection==='__loose'||(openSection===null&&!__any);return <div className={'s3mm-sec'+(open?' on':'')}>
   <div className="s3mm-head" onClick={()=>setOpenSection(open?null:'__loose')}>
    <ChevronLeft size={16} className={'s3mm-chev'+(open?' on':'')}/>
    <b>عام</b>
    <span className="s3mm-count">{sareePlural(__loose.length)}</span>
   </div>
   {open&&<div className="s3mm-body">{__loose.map(p=><div className="s3mm-row" key={p.id}>
     <button type="button" className={'s3mm-sw'+(p.available!==false?' on':'')} aria-label={p.available!==false?'إيقاف المنتج':'إتاحة المنتج'} onClick={()=>void runAct(()=>toggleServerProduct(p))}><i/></button>
     <div className="s3mm-info"><b>{p.name}</b><small><SareePrice id={p.id} price={p.price}/></small></div>
     <span className="s3mm-thumb">{p.imageUrl?<img src={p.imageUrl} alt="" loading="lazy" decoding="async"/>:(p.emoji||'🍽')}</span>
    </div>)}</div>}
  </div>;})()}
  {newSectionOpen?"""

def main() -> int:
    s = APP.read_text(encoding='utf-8')
    if '__loose' in s:
        print('already applied'); return 0
    i = s.find('const [openSection,setOpenSection]')
    j = s.find('const sareePlural=', i)
    if i == -1 or j == -1:
        print('state block not found'); return 1
    k = s.find('\n', j)
    s = s[:i] + s[k+1:]
    if s.count(CHAIN_OLD) != 1:
        print('chain anchor count', s.count(CHAIN_OLD)); return 1
    s = s.replace(CHAIN_OLD, CHAIN_NEW, 1)
    if s.count('export default function App(){') != 1:
        print('component anchor'); return 1
    s = s.replace('export default function App(){', HELPER + 'export default function App(){', 1)
    for old, new, name in [(SUB_OLD, SUB_NEW, 'subtitle'), (MAP_OLD, MAP_NEW, 'map'), (CLOSE_OLD, CLOSE_NEW, 'close')]:
        if s.count(old) != 1:
            print(name, 'anchor count', s.count(old)); return 1
        s = s.replace(old, new, 1)
    APP.write_text(s, encoding='utf-8')
    print('menu state at component scope; loose products under عام')
    return 0

sys.exit(main())
