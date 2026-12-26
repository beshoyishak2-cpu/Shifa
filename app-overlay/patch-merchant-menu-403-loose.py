#!/usr/bin/env python3
"""Build 403 - products with no section still show up on the merged menu screen.
They get a «عام» group (the same word the product form uses for no section),
and the first group that actually has products opens by default."""
import pathlib, sys

APP = pathlib.Path('src/App.tsx')

OLD_MAP = "{merchantSections.map((sec,secIdx)=>{const items=products.filter(p=>p.storeId===merchantIds[0]&&String(p.sectionId||'')===sec.id);const open=openSection===null?secIdx===0:openSection===sec.id;"
NEW_MAP = "{(()=>{const __all=products.filter(p=>p.storeId===merchantIds[0]);const __nonEmpty=merchantSections.map(s2=>__all.some(p=>String(p.sectionId||'')===s2.id));const __first=__nonEmpty.indexOf(true);return merchantSections.map((sec,secIdx)=>{const items=__all.filter(p=>String(p.sectionId||'')===sec.id);const open=openSection===null?(secIdx===__first):openSection===sec.id;"

LOOSE = """})})()}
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
  </div>;})()}"""

def main() -> int:
    s = APP.read_text(encoding='utf-8')
    if '__loose' in s:
        print('already applied'); return 0
    if s.count(OLD_MAP) != 1:
        print('map anchor count', s.count(OLD_MAP)); return 1
    i = s.find(OLD_MAP)
    s = s[:i] + NEW_MAP + s[i+len(OLD_MAP):]
    close = "})}\n  {newSectionOpen?"
    if s.count(close) != 1:
        print('close anchor count', s.count(close)); return 1
    s = s.replace(close, LOOSE + "\n  {newSectionOpen?", 1)
    APP.write_text(s, encoding='utf-8')
    print('loose products group added')
    return 0

sys.exit(main())
