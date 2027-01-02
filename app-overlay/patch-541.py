#!/usr/bin/env python3
"""541 — عدّاد المندوب + موقع المتجر من لوحة الإدارة.

(١٠) شاشة مهام المندوب: عدادات «الجديد/الجاري/المنتهية» كانت بتعدّ المشاوير
     (مشوار خاص) مع طلبات المتاجر، فالعدّاد بيزيد من غير ما تلاقي طلب في التاب.
     بقى الطلبات لوحدها في التلات تابات، والمشاوير ليها تاب رابع «المشاوير».
(١٧) لوحة الإدارة: زرار «الموقع» على كل منشأة بيفتح خريطة، الأدمن يحدد مكان
     المتجر بنفسه ويحفظه في merchants.latitude/longitude.
"""

from pathlib import Path

APP = Path('src') / 'App.tsx'
text = APP.read_text(encoding='utf-8')


def rep(old, new, n=1, label=''):
    global text
    found = text.count(old)
    if found == 0 and new in text:
        return
    if found != n:
        raise SystemExit(f'patch-541 [{label}]: expected {n} match(es) of {old[:80]!r}, found {found}')
    text = text.replace(old, new)


# ───────────────────────── (١٠) عدادات المندوب ─────────────────────────
rep("s3DriverTab,setS3DriverTab]=useState<'new'|'active'|'done'>('new');",
    "s3DriverTab,setS3DriverTab]=useState<'new'|'active'|'done'|'errand'>('new');",
    label='tab-state')

rep("const newList=rows.filter(isOpen);const activeList=rows.filter(o=>isMine(o)&&!isDoneO(o));const doneList=rows.filter(o=>isMine(o)&&isDoneO(o));const cur=s3DriverTab==='new'?newList:s3DriverTab==='active'?activeList:doneList;",
    "const isErrandRow=(o:Order)=>o.kind==='مشوار خاص';"
    "const newList=rows.filter(o=>!isErrandRow(o)&&isOpen(o));"
    "const activeList=rows.filter(o=>!isErrandRow(o)&&isMine(o)&&!isDoneO(o));"
    "const doneList=rows.filter(o=>!isErrandRow(o)&&isMine(o)&&isDoneO(o));"
    "const errandList=rows.filter(o=>isErrandRow(o)&&!isDoneO(o)&&(isMine(o)||!o.courierId));"
    "const cur=s3DriverTab==='new'?newList:s3DriverTab==='active'?activeList:s3DriverTab==='done'?doneList:errandList;",
    label='lists')

rep("const emptyMsg=s3DriverTab==='new'?'مفيش طلبات جديدة دلوقتي':s3DriverTab==='active'?'مفيش طلبات جارية':'مفيش طلبات منتهية';",
    "const emptyMsg=s3DriverTab==='new'?'مفيش طلبات جديدة دلوقتي':s3DriverTab==='active'?'مفيش طلبات جارية':s3DriverTab==='done'?'مفيش طلبات منتهية':'مفيش مشاوير متاحة دلوقتي';",
    label='empty-msg')

rep("onClick={()=>setS3DriverTab('done')}>{'المنتهية · '}<b data-ltr>{arCount(doneList.length)}</b></button>",
    "onClick={()=>setS3DriverTab('done')}>{'المنتهية · '}<b data-ltr>{arCount(doneList.length)}</b></button>"
    "<button type=\"button\" className={'s3-mo-tab'+(s3DriverTab==='errand'?' on':'')} aria-pressed={s3DriverTab==='errand'} onClick={()=>setS3DriverTab('errand')}>{'المشاوير · '}<b data-ltr>{arCount(errandList.length)}</b></button>",
    label='errand-chip')

# ───────────────────────── (١٧) موقع المتجر من الإدارة ─────────────────────────
rep("from('merchants').select('id,name,service_type,is_active,is_open,pharmacist_verified')",
    "from('merchants').select('id,name,service_type,is_active,is_open,pharmacist_verified,latitude,longitude')",
    2,
    label='partners-select')

rep("const createAdminMerchant=async()=>{",
    "const [merchantLoc,setMerchantLoc]=useState<{id:string;name:string;lat:number|null;lng:number|null}|null>(null);\n"
    " const saveMerchantLocation=async()=>{if(!backendReady||!supabase||!merchantLoc)return;"
    "if(merchantLoc.lat==null||merchantLoc.lng==null){notifyE('حدد مكان المتجر على الخريطة الأول');return;}"
    "const {error}=await supabase.from('merchants').update({latitude:merchantLoc.lat,longitude:merchantLoc.lng}).eq('id',merchantLoc.id);"
    "if(error){notifyE('تعذر حفظ موقع المتجر: '+sareeErr(error));return;}"
    "setAdminPartners(v=>v.map((x:any)=>String(x.id)===String(merchantLoc.id)?{...x,latitude:merchantLoc.lat,longitude:merchantLoc.lng}:x));"
    "setMerchantLoc(null);notify('تم حفظ موقع المتجر');};\n"
    " const createAdminMerchant=async()=>{",
    label='loc-state')

rep("<button className=\"outline\" disabled={actBusy} onClick={()=>void runAct(()=>setMerchantActive(m.id,!m.is_active))}>",
    "<button className=\"outline\" onClick={()=>setMerchantLoc({id:m.id,name:m.name,lat:(m as any).latitude??null,lng:(m as any).longitude??null})}>{(m as any).latitude!=null?'الموقع ✓':'حدد الموقع'}</button>"
    "<button className=\"outline\" disabled={actBusy} onClick={()=>void runAct(()=>setMerchantActive(m.id,!m.is_active))}>",
    label='loc-button')

rep("<button className=\"primary\" disabled={actBusy} onClick={()=>void runAct(()=>assignMerchantOwner())}>{actBusy?'جاري التنفيذ...':'ربط الحساب'}</button></section></>}",
    "<button className=\"primary\" disabled={actBusy} onClick={()=>void runAct(()=>assignMerchantOwner())}>{actBusy?'جاري التنفيذ...':'ربط الحساب'}</button></section>"
    "{merchantLoc&&<div className=\"overlay saree-item-overlay\" onClick={()=>setMerchantLoc(null)}><div className=\"dialog saree-item-sheet\" onClick={e=>e.stopPropagation()}>"
    "<div className=\"saree-sheet-head\"><h2>موقع {merchantLoc.name}</h2><button className=\"saree-circle-btn\" aria-label=\"إغلاق\" onClick={()=>setMerchantLoc(null)}><X size={16}/></button></div>"
    "<div className=\"saree-item-body\">"
    "<p className=\"muted\" style={{margin:0}}>اضغط على الخريطة أو حرّك الدبوس لحد مكان المتجر بالظبط، وبعدها احفظ.</p>"
    "<SareeMapPick lat={merchantLoc.lat} lng={merchantLoc.lng} onPick={(la:number,ln:number)=>setMerchantLoc(v=>v?{...v,lat:la,lng:ln}:v)} height={230} hint=\"اضغط على الخريطة لتحديد مكان المتجر\"/>"
    "<small className=\"muted\" dir=\"ltr\">{merchantLoc.lat!=null&&merchantLoc.lng!=null?(Number(merchantLoc.lat).toFixed(5)+', '+Number(merchantLoc.lng).toFixed(5)):'مفيش موقع متسجل'}</small>"
    "<button type=\"button\" className=\"primary full\" disabled={actBusy||merchantLoc.lat==null||merchantLoc.lng==null} onClick={()=>void runAct(saveMerchantLocation)}>{actBusy?'جاري الحفظ...':'حفظ موقع المتجر'}</button>"
    "<button type=\"button\" className=\"outline full\" onClick={()=>setMerchantLoc(null)}>إلغاء</button>"
    "</div></div></div>}"
    "</>}",
    label='loc-sheet')

APP.write_text(text, encoding='utf-8')
print('patch-541: applied (10 courier counters split from errands, 17 merchant location from the admin panel)')
