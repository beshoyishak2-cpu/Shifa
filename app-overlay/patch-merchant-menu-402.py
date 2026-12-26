#!/usr/bin/env python3
"""Build 402 - the merchant «المنيو والأقسام» screen, merged as approved.

Layout merge only: the existing sections, products, CSV export, section
add/rename/delete and the availability toggle are reused as-is. The previous
management panels stay reachable under «إدارة متقدمة» so nothing is lost."""
import pathlib, sys

APP = pathlib.Path('src/App.tsx')
CSS = pathlib.Path('src/style.css')

STATE = """const [openSection,setOpenSection]=useState<string|null>(null);
 const [newSectionOpen,setNewSectionOpen]=useState(false);
 const sareePlural=(n:number)=>{if(n===0)return 'مفيش منتجات';if(n===1)return 'منتج واحد';if(n===2)return 'منتجان';return sareeDigits(String(n))+(n<=10?' منتجات':' منتج');};
 """

NEW = """{role==='merchant'&&tab==='inventory'&&<><h1 className="s3mm-title">المنيو والأقسام</h1>
 <div className="s3mm-sub">{stores.find(x=>x.id===merchantIds[0])?.name||'متجرك'} · {sareePlural(products.filter(p=>merchantIds.includes(p.storeId)).length)}</div>
 <div className="panel-head" style={{marginBottom:6}}><span className="muted">تصدير المنيو يطلع ملف CSV بيفتح في إكسل</span><button type="button" className="outline" onClick={()=>exportMenuCsv()}>تصدير المنيو CSV</button></div>
 <section className="s3mm-list">
  {(()=>{const __all=products.filter(p=>p.storeId===merchantIds[0]);const __nonEmpty=merchantSections.map(s2=>__all.some(p=>String(p.sectionId||'')===s2.id));const __first=__nonEmpty.indexOf(true);return merchantSections.map((sec,secIdx)=>{const items=__all.filter(p=>String(p.sectionId||'')===sec.id);const open=openSection===null?(secIdx===__first):openSection===sec.id;return <div className={'s3mm-sec'+(open?' on':'')} key={sec.id}>
   <div className="s3mm-head" onClick={()=>setOpenSection(open?null:sec.id)}>
    <ChevronLeft size={16} className={'s3mm-chev'+(open?' on':'')}/>
    <b>{sec.name}</b>
    <span className="s3mm-count">{sareePlural(items.length)}</span>
    <button type="button" className="s3mm-ico" disabled={sectionBusy} aria-label="تعديل اسم القسم" onClick={(e)=>{e.stopPropagation();void renameStoreSection(sec);}}>✎</button>
    <button type="button" className="s3mm-ico del" disabled={sectionBusy} aria-label="حذف القسم" onClick={(e)=>{e.stopPropagation();void deleteStoreSection(sec);}}><Trash2 size={15}/></button>
   </div>
   {open&&<div className="s3mm-body">{items.map(p=><div className="s3mm-row" key={p.id}>
     <button type="button" className={'s3mm-sw'+(p.available!==false?' on':'')} aria-label={p.available!==false?'إيقاف المنتج':'إتاحة المنتج'} onClick={()=>void runAct(()=>toggleServerProduct(p))}><i/></button>
     <div className="s3mm-info"><b>{p.name}</b><small><SareePrice id={p.id} price={p.price}/></small></div>
     <span className="s3mm-thumb">{p.imageUrl?<img src={p.imageUrl} alt="" loading="lazy" decoding="async"/>:(p.emoji||'🍽')}</span>
    </div>)}{!items.length&&<div className="s3mm-empty">مفيش منتجات في القسم ده.</div>}</div>}
   </div>;})})()}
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
  {newSectionOpen?<div className="s3mm-newform"><input value={newSectionName} onChange={e=>setNewSectionName(e.target.value)} placeholder="اسم القسم"/><button type="button" className="primary" disabled={sectionBusy} onClick={()=>{void (async()=>{await addStoreSection();setNewSectionOpen(false);})();}}>{sectionBusy?'جاري الحفظ...':'إضافة'}</button></div>:<button type="button" className="s3mm-new" onClick={()=>setNewSectionOpen(true)}>+ قسم جديد</button>}
 </section>
 <div className="s3mm-cta"><button type="button" className="primary" onClick={()=>{const el=document.getElementById('s3mm-add-product');if(el)el.scrollIntoView({behavior:'smooth',block:'start'});}}>إضافة منتج جديد</button></div>
 <details className="s3mm-adv"><summary>إدارة متقدمة — إضافة منتج، اختيارات، عروض، نقل بين الأقسام</summary>
 """

CSSBLOCK = """
/* ===== build 402: merchant menu + sections (merged screen) ===== */
.s3mm-title{font-size:20px;margin:4px 0 2px}
.s3mm-sub{font-size:12px;color:var(--muted);margin:0 0 12px}
.s3mm-list{display:flex;flex-direction:column;gap:9px;margin:6px 0 4px}
.s3mm-sec{background:var(--surface);border:1px solid var(--line);border-radius:16px;overflow:hidden}
.s3mm-head{display:flex;align-items:center;gap:8px;padding:12px 13px;cursor:pointer}
.s3mm-head b{font-size:14px}
.s3mm-chev{transition:transform .18s;color:var(--muted);flex:none}
.s3mm-chev.on{transform:rotate(-90deg)}
.s3mm-count{font-size:11px;color:var(--muted);background:var(--soft);border-radius:999px;padding:3px 9px;margin-inline-start:auto;white-space:nowrap}
.s3mm-ico{width:32px;height:32px;border-radius:10px;background:transparent;border:1px solid var(--line);color:var(--muted);display:grid;place-items:center;font-size:14px;flex:none;cursor:pointer}
.s3mm-ico.del{color:#D24A43;border-color:rgba(210,74,67,.35)}
.s3mm-body{border-top:1px solid var(--line);padding:2px 13px 8px}
.s3mm-row{display:flex;align-items:center;gap:10px;padding:10px 0;border-bottom:1px solid var(--line)}
.s3mm-row:last-child{border-bottom:0}
.s3mm-sw{width:44px;height:26px;border-radius:999px;background:#CBD5E1;border:0;position:relative;flex:none;transition:background .16s;cursor:pointer;padding:0}
.s3mm-sw i{position:absolute;top:3px;left:3px;width:20px;height:20px;border-radius:50%;background:#fff;transition:left .16s}
.s3mm-sw.on{background:#0A2550}
.s3mm-sw.on i{left:21px}
.app.dark .s3mm-sw{background:#1E3355}
.app.dark .s3mm-sw.on{background:#FF7B1C}
.s3mm-info{display:flex;flex-direction:column;gap:2px;flex:1;min-width:0}
.s3mm-info b{font-size:13px}
.s3mm-info small{font-size:11px;color:var(--muted)}
.s3mm-thumb{width:46px;height:46px;border-radius:12px;background:var(--soft);display:grid;place-items:center;overflow:hidden;flex:none;font-size:20px}
.s3mm-thumb img{width:100%;height:100%;object-fit:cover}
.s3mm-empty{font-size:11px;color:var(--muted);padding:10px 0}
.s3mm-new{border:1.5px dashed var(--line);background:transparent;color:var(--green);border-radius:14px;padding:13px;font:inherit;font-weight:800;font-size:13px;cursor:pointer}
.s3mm-newform{display:flex;gap:8px}
.s3mm-newform input{flex:1;min-width:0;border:1px solid var(--line);border-radius:12px;padding:11px;background:var(--surface);color:var(--ink);font:inherit}
.s3mm-cta{position:sticky;bottom:10px;margin:12px 0 6px}
.s3mm-cta .primary{width:100%;min-height:50px;border-radius:14px;font-size:14px}
.s3mm-adv{margin-top:14px}
.s3mm-adv>summary{font-size:12px;font-weight:800;color:var(--muted);cursor:pointer;padding:8px 0}
/* ===== end build 402 ===== */
"""

START = "{role==='merchant'&&tab==='inventory'&&<><h1>المنتجات والمخزون</h1>"
FORM  = '<section className="panel form-panel"><h2>إضافة منتج جديد إلى المتجر</h2>'
TAIL  = "onSaved={(v:SareeBadgeDates)=>setProducts(list=>list.map(x=>x.id===p.id?{...x,badge:v.badge,badgeStarts:v.starts,badgeEnds:v.ends}:x))}/></div>)}</section></>}"
STATE_ANCHOR = "newSectionName,setNewSectionName]=useState('')"

def main() -> int:
    s = APP.read_text(encoding='utf-8')
    if 's3mm-list' in s:
        print('already applied'); return 0
    for name, anchor in [('start', START), ('form', FORM), ('tail', TAIL), ('state', STATE_ANCHOR)]:
        if s.count(anchor) != 1:
            print(f'ANCHOR {name} count={s.count(anchor)} - abort'); return 1
    i0 = s.find(STATE_ANCHOR)
    j0 = s.rfind('const [', 0, i0)
    if i0 == -1 or j0 == -1:
        print('state anchor missing'); return 1
    s = s[:j0] + STATE + s[j0:]
    i = s.find(START); j = s.find(FORM, i)
    s = s[:i] + NEW + s[j:]
    s = s.replace(TAIL, TAIL[:-len('</section></>}')] + '</section></details></>}')
    APP.write_text(s, encoding='utf-8')
    css = CSS.read_text(encoding='utf-8')
    st = css.find('/* ===== build 402')
    en = css.find('/* ===== end build 402 ===== */')
    if st != -1:
        css = css[:st] + (css[en+len('/* ===== end build 402 ===== */'):] if en != -1 else '')
    CSS.write_text(css.rstrip('\n') + '\n' + CSSBLOCK, encoding='utf-8')
    print('merchant menu merged; css added')
    return 0

sys.exit(main())
