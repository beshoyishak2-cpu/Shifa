# 352: شاشة «طلبات المتجر» بالتصميم اللي اتختار (معاينة ١) + عرض أرقام الموبايل LTR في كل التطبيق
from pathlib import Path
APP=Path('src/App.tsx'); CSS=Path('src/style.css')
s=APP.read_text(encoding='utf-8')
if 's3mo-card' in s:
    print('merchant orders 352: already applied'); raise SystemExit(0)

PRIMARY = r'''const primaryOf=(o:Order)=>{
   if(o.status==='جديد')return <button className="s3mo-pri" disabled={actBusy} onClick={()=>void runAct(()=>updateServerOrder(o,'تم القبول'))}><CheckCircle2 size={15}/>{actBusy?'جاري التنفيذ...':'قبول الطلب'}</button>;
   if(o.status==='تم القبول')return <button className="s3mo-pri navy" disabled={actBusy} onClick={()=>void runAct(()=>updateServerOrder(o,'قيد التجهيز'))}>{actBusy?'جاري التنفيذ...':'ابدأ التجهيز'}</button>;
   if(o.status==='قيد التجهيز')return <button className="s3mo-pri navy" disabled={actBusy} onClick={()=>void runAct(()=>updateServerOrder(o,'جاهز للاستلام'))}>{actBusy?'جاري التنفيذ...':'جاهز للاستلام'}</button>;
   if(o.status==='جاهز للاستلام'&&!o.courierId){const dsp=s3Dispatch[String(o.id)];const when=dsp&&dsp.last?s3MoClock(dsp.last):'';return <button className="s3mo-pri navy" disabled={actBusy} onClick={()=>void runAct(()=>s3MoRequestCourier(o))}>{actBusy?'جاري الإرسال...':(dsp&&dsp.rounds>0?'اطلب مندوب تاني':'اطلب مندوب')}{when?<span className="s3mo-pri-note">{when}</span>:null}</button>;}
   if(o.status==='جاهز للاستلام'||o.status==='تم تعيين مندوب'||o.status==='في الطريق')return <span className="s3mo-wait">مستني المندوب يستلم</span>;
   return <button className="s3mo-ghost" onClick={()=>openInvoice(o)}>الفاتورة</button>;
  };
  '''

CARD = r'''const cardOf=(o:Order)=>{
   const payable=o.total+o.delivery-(o.discount||0);
   const kind=chipOf(o.status);
   const ap=addrOf(o);
   const tel=String(o.phone||'').replace(/[^\d+]/g,'');
   const isNew=o.status==='جديد';
   const done=isDoneO(o);
   const wait=isNew?sareeWaitAr(o.createdAt):'';
   const initial=String(o.customer||'ع').trim().charAt(0)||'ع';
   const route=o.deliveryMapUrl?sareeRouteUrl(o):'';
   const stN=stepN(o.status);
   const STEPS:[string,number][]=[['اتقبل',1],['بيتجهّز',2],['خرج مع الكابتن',3]];
   const kebab=<button className="s3mo-kebab" aria-label="أوامر تانية" aria-expanded={s3MOMenu===o.id} onClick={()=>setS3MOMenu(v=>v===o.id?null:o.id)}>⋯</button>;
   const menu=s3MOMenu===o.id?<div className="s3mo-menu">
     {(o.status==='جديد'||o.status==='تم القبول')?<button disabled={actBusy} onClick={()=>{setS3MOMenu(null);backendReady?setRejectTarget({id:o.id,number:o.number}):void runAct(()=>updateServerOrder(o,'ملغي'))}}>{o.status==='جديد'?'رفض بسبب':'رفض/إلغاء'}</button>:null}
     <button onClick={()=>{setS3MOMenu(null);openInvoice(o)}}>فاتورة</button>
     {isUuid(o.id)?<button onClick={()=>{setS3MOMenu(null);openOrderChat(o.id,'merchant')}}>شات الطلب</button>:null}
     {route?<a href={route} onClick={()=>setS3MOMenu(null)}>فتح موقع التسليم</a>:null}
     {isUuid(o.id)&&o.status==='تم التسليم'&&o.kind!=='مشوار خاص'?<button onClick={()=>{setS3MOMenu(null);openDeliveryProof(o.id)}}>صورة التسليم</button>:null}
     {backendReady&&isUuid(o.id)&&done?(s3ShowHidden?<button onClick={()=>{setS3MOMenu(null);void restoreOrder(o)}}>إرجاع</button>:<button onClick={()=>{setS3MOMenu(null);void hideOrder(o)}}>إخفاء</button>):null}
   </div>:null;
   if(done){
     const dwhen=o.deliveredAt?s3MoClock(o.deliveredAt):'';
     return <article className="s3mo-card is-done" key={o.id}>
      <div className="s3mo-body">
       <div className="s3mo-r1"><b className="s3mo-num off">#{arDig(o.number)}</b><span className={'s3mo-chip '+kind}>{sareeStatusText(o.status,o.kind)}</span><span className="s3mo-when">{s3MoWhen(o.createdAt)}</span></div>
       <div className="s3mo-done-row"><span className="s3mo-av sm">{initial}</span><b>{o.customer||'عميل'}</b><b className="s3mo-done-amt">{money(payable)}</b></div>
       <div className="s3mo-done-note">{dwhen?<><CheckCircle2 size={12}/> اتسلّم {dwhen} · </>:null}<span className="s3mo-done-txt">{o.payment||'الدفع عند الاستلام'} · {money(o.total)} + {money(o.delivery)} توصيل</span>{kebab}</div>
      </div>{menu}
     </article>;
   }
   return <article className={'s3mo-card'+(isNew?' is-pending':'')} key={o.id}>
    {isNew&&wait?<div className="s3mo-urg"><Clock3 size={13}/> مستني قرارك · الطلب فاتح {wait}</div>:null}
    <div className="s3mo-body">
     <div className="s3mo-r1"><b className="s3mo-num">#{arDig(o.number)}</b><span className={'s3mo-chip '+kind}>{sareeStatusText(o.status,o.kind)}</span><span className="s3mo-when">{s3MoWhen(o.createdAt)}</span></div>
     <div className="s3mo-cust"><span className={'s3mo-av'+(isNew?'':' blue')}>{initial}</span><div className="s3mo-nm"><b>{o.customer||'عميل'}</b>{o.phone?<small dir="ltr">{s3MoPhoneParts(o.phone).map((g,i)=><bdi key={i}>{g}</bdi>)}</small>:null}</div>{tel?<a className="s3mo-call" href={'tel:'+tel}><Phone size={13}/> اتصال</a>:null}</div>
     {o.address?<div className="s3mo-addr"><MapPin size={14}/><div className="s3mo-addr-txt"><b>{ap.l1}</b>{ap.l2||''}</div>{route?<a className="s3mo-map" href={route} aria-label="موقع التسليم"><Navigation size={15}/></a>:null}</div>:null}
     {o.notes?<div className="s3mo-notes">📝 {o.notes}</div>:null}
     {!isNew?<div className="s3mo-steps">{STEPS.map(([t,n])=><div key={String(n)} className={'s3mo-step'+(stN>=n?' ok':(n===stN+1?' cur':''))}><i>{stN>=n?'✓':''}</i><span>{t}</span></div>)}</div>:null}
     <div className="s3mo-tot"><div><small>الإجمالي + التوصيل</small><em>{money(o.total)} + {money(o.delivery)} توصيل · {o.payment||'الدفع عند الاستلام'}</em></div><b>{money(payable)}</b></div>
     <div className="s3mo-act">{primaryOf(o)}{o.status==='جديد'?<button className="s3mo-ghost" disabled={actBusy} onClick={()=>backendReady?setRejectTarget({id:o.id,number:o.number}):void runAct(()=>updateServerOrder(o,'ملغي'))}>رفض</button>:null}{!isNew?<button className="s3mo-ghost" onClick={()=>openInvoice(o)}>تفاصيل</button>:null}{kebab}</div>
    </div>{menu}
   </article>;
  };
  '''

i=s.index('const primaryOf=(o:Order)=>{')
j=s.index('const cardOf=(o:Order)=>{')
k=s.index('const emptyText=')
s = s[:i] + PRIMARY + CARD + s[k:]

# helper: عنوان الطلب على سطرين + خطوة التقدّم
anchor='const chipOf=(st:OrderStatus)=>'
add=("const addrOf=(o:Order)=>{const p=String(o.address||'').split(' – ').map(x=>x.trim()).filter(Boolean);return {l1:p.slice(0,2).join(' · ')||String(o.address||''),l2:p.slice(2).join(' · ')}};\n"
     "  const stepN=(st:OrderStatus)=>(st==='جاهز للاستلام'||st==='تم تعيين مندوب'||st==='في الطريق')?2:1;\n  ")
HEAD_OLD='<div className="s3-mo-head"><h1>طلبات المتجر</h1></div>\n   <div className="s3-mo-shop"><b>{m0?.name||\'متجري\'}</b>{m0?<span className={openNow?\'s3-mo-open\':\'s3-mo-open off\'}>{openNow?\'مفتوح\':\'مقفول\'}</span>:null}{s3Hidden.size>0?<button className="s3-mo-hid" onClick={()=>setS3ShowHidden(v=>!v)}>{s3ShowHidden?\'الطلبات العادية\':\'المخفية\'} · {arNum(s3Hidden.size)}</button>:null}</div>'
HEAD_NEW='<div className="s3-mo-head"><h1>طلبات المتجر</h1>{m0?<span className={"s3mo-shopchip"+(openNow?"":" off")}>● {m0.name} · {openNow?"مفتوح":"مقفول"}</span>:null}{s3Hidden.size>0?<button className="s3-mo-hid" onClick={()=>setS3ShowHidden(v=>!v)}>{s3ShowHidden?"الطلبات العادية":"المخفية"} · {arNum(s3Hidden.size)}</button>:null}</div>'
if HEAD_OLD in s:
    s=s.replace(HEAD_OLD,HEAD_NEW,1)
else:
    raise SystemExit('head anchor not found')
s=s.replace(anchor, add+anchor, 1)
APP.write_text(s,encoding='utf-8')

# أرقام الموبايل: LTR معزولة في كل الشاشات
EXPRS=['o.phone','offer.phone',"u.phone||'بدون هاتف'","invoiceOrder.phone||'—'",'transferPhone',
       'appSettings.transfer_phone',"c.phone || 'لا يوجد هاتف'","d.phone || 'رقم الهاتف غير مسجل'",
       "m.phone || 'لا يوجد هاتف'","o.customer_phone ? ' · ' + o.customer_phone : ''",
       "o.customer_phone||'لا يوجد هاتف'",'r.patient_phone',"driver.phone || 'رقم الهاتف غير مسجل'",
       't.profiles?.phone || t.customer_id','a.phone',"customer.phone||'بدون رقم'",'wallet.phone']
files=[Path('src/App.tsx')]+sorted(Path('src').glob('*.tsx'))
done=[]
for f in files:
    t=f.read_text(encoding='utf-8'); orig=t; n=0
    for e in EXPRS:
        old='{'+e+'}'; new='<bdi dir="ltr" className="s3-ph">{'+e+'}</bdi>'
        out=[]; pos=0; changed=False
        while True:
            q=t.find(old,pos)
            if q<0: break
            pre=t[max(0,q-48):q]
            if ('bdi' in pre) or ('dir="ltr"' in pre) or ('s3-ph' in pre):
                out.append(t[pos:q+len(old)]); pos=q+len(old); continue
            out.append(t[pos:q]); out.append(new); pos=q+len(old); changed=True; n+=1
        out.append(t[pos:]); t=''.join(out)
    if n:
        f.write_text(t,encoding='utf-8'); done.append((f.name,n))
print('phone ltr:',done)

# CSS
c=CSS.read_text(encoding='utf-8')
if '.s3mo-card' not in c:
    c += """
/* 352: طلبات المتجر — كارت كامل لكل طلب */
.s3mo-card{position:relative;background:#fff;border:1px solid #E3E9EF;border-radius:16px;overflow:hidden;box-shadow:0 1px 2px rgba(3,29,51,.04)}
.s3mo-card.is-pending{border-color:#F6D3B6;box-shadow:0 8px 22px rgba(239,136,67,.10)}
.s3mo-card.is-done{opacity:.94}
.s3mo-urg{display:flex;align-items:center;gap:6px;background:#FFF7EF;color:#B4531F;border-bottom:1px solid #F8E3D0;font-size:11px;font-weight:800;padding:7px 13px}
.s3mo-urg svg{flex:none}
.s3mo-body{padding:12px 13px 11px}
.s3mo-r1{display:flex;align-items:center;gap:7px}
.s3mo-num{background:#064072;color:#fff;font-size:11px;font-weight:900;padding:3px 8px;border-radius:7px;direction:ltr;unicode-bidi:isolate;display:inline-block;white-space:nowrap}
.s3mo-num.off{background:#5B6B7C}
.s3mo-when{margin-inline-start:auto;color:#84909D;font-size:10.5px;font-weight:700;white-space:nowrap}
.s3mo-chip{font-size:10.5px;font-weight:900;padding:3px 9px;border-radius:20px;white-space:nowrap;background:#FDF1E8;color:#C2662B}
.s3mo-chip.new{background:#FBEAE9;color:#C62828}
.s3mo-chip.done{background:#F1F4F7;color:#6B7A88}
.s3mo-chip.cancel{background:#FBEAE9;color:#B23A32}
.s3mo-cust{display:flex;align-items:center;gap:9px;margin-top:10px}
.s3mo-av{width:34px;height:34px;border-radius:11px;background:#FDF1E8;color:#B4531F;display:grid;place-items:center;font-size:15px;font-weight:900;flex:none}
.s3mo-av.blue{background:#EAF2FA;color:#0B4F86}
.s3mo-av.sm{width:28px;height:28px;border-radius:9px;font-size:13px}
.s3mo-nm{min-width:0}
.s3mo-nm b{display:block;font-size:14px;font-weight:900;color:#031D33;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.s3mo-nm small{display:block;font-size:10.5px;font-weight:700;color:#84909D;direction:ltr;unicode-bidi:isolate;text-align:right;white-space:nowrap}
.s3mo-call{margin-inline-start:auto;flex:none;display:inline-flex;align-items:center;gap:5px;border:1.5px solid #EF8843;color:#C9622A;background:#fff;border-radius:10px;padding:6px 9px;font-size:10px;font-weight:900;text-decoration:none}
.s3mo-addr{display:flex;align-items:flex-start;gap:7px;background:#F5F7FA;border:1px solid #E3E9EF;border-radius:11px;padding:8px 10px;margin-top:10px}
.s3mo-addr>svg{flex:none;color:#EF8843;margin-top:2px}
.s3mo-addr-txt{font-size:11px;line-height:1.75;color:#5B6B7C;font-weight:600;min-width:0;word-break:break-word}
.s3mo-addr-txt b{color:#031D33;font-weight:800;display:block}
.s3mo-map{margin-inline-start:auto;flex:none;color:#0B4F86;display:grid;place-items:center;text-decoration:none;padding:2px}
.s3mo-notes{margin-top:8px;font-size:11px;font-weight:700;color:#8A6A2F;background:#FFFBF4;border:1px solid #F3E6CE;border-radius:10px;padding:7px 9px}
.s3mo-steps{display:flex;margin-top:11px}
.s3mo-step{flex:1;display:flex;flex-direction:column;align-items:center;gap:4px;position:relative}
.s3mo-step span{font-size:8.5px;font-weight:800;color:#84909D;white-space:nowrap}
.s3mo-step i{width:16px;height:16px;border-radius:50%;background:#EEF2F6;border:1.5px solid #DFE6EE;display:grid;place-items:center;color:#fff;font-size:9px;font-style:normal;z-index:1}
.s3mo-step.ok i{background:#2E7D32;border-color:#2E7D32}
.s3mo-step.cur i{background:#EF8843;border-color:#EF8843;box-shadow:0 0 0 4px #FDECE1}
.s3mo-step.ok span,.s3mo-step.cur span{color:#031D33}
.s3mo-step:not(:last-child):after{content:'';position:absolute;top:7px;inset-inline-end:50%;width:100%;height:2px;background:#E6ECF2;z-index:0}
.s3mo-step.ok:not(:last-child):after{background:#BFE0C2}
.s3mo-tot{display:flex;align-items:flex-end;gap:8px;margin-top:10px}
.s3mo-tot small{display:block;font-size:10px;color:#84909D;font-weight:700;line-height:1.6}
.s3mo-tot em{display:block;font-style:normal;font-size:9.5px;color:#A5AEB7;font-weight:700}
.s3mo-tot>b{margin-inline-start:auto;font-size:19px;font-weight:900;letter-spacing:-.3px;color:#031D33;white-space:nowrap}
.s3mo-act{display:flex;gap:8px;margin-top:11px}
.s3mo-pri{flex:1;height:44px;border-radius:12px;background:#EF8843;color:#fff;font-family:inherit;font-size:12.5px;font-weight:900;display:flex;align-items:center;justify-content:center;gap:6px;box-shadow:0 8px 16px rgba(239,136,67,.28);border:0}
.s3mo-pri.navy{background:#064072;box-shadow:0 8px 16px rgba(6,64,114,.22)}
.s3mo-pri-note{font-size:9px;font-weight:800;opacity:.82;margin-inline-start:6px}
.s3mo-ghost{flex:none;min-width:86px;height:44px;border-radius:12px;background:#fff;border:1.5px solid #E3E9EF;color:#5B6B7C;font-family:inherit;font-size:12.5px;font-weight:900}
.s3mo-kebab{flex:none;width:44px;height:44px;border-radius:12px;background:#F5F7FA;border:1px solid #E3E9EF;color:#5B6B7C;font-size:16px;font-weight:900;line-height:1}
.s3mo-wait{flex:1;height:44px;border-radius:12px;background:#F1F4F7;color:#5B6B7C;font-size:12px;font-weight:800;display:flex;align-items:center;justify-content:center}
.s3mo-done-row{display:flex;align-items:center;gap:9px;margin-top:9px}
.s3mo-done-row b{font-size:13.5px;font-weight:900;color:#031D33;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.s3mo-done-amt{margin-inline-start:auto;color:#5B6B7C !important;font-size:15px !important;white-space:nowrap}
.s3mo-done-note{display:flex;align-items:center;gap:5px;margin-top:9px;font-size:10px;font-weight:700;color:#84909D}
.s3mo-done-note svg{flex:none;color:#2E7D32}
.s3mo-done-txt{min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.s3mo-done-note .s3mo-kebab{margin-inline-start:auto;width:32px;height:32px;font-size:14px;border-radius:10px;flex:none}
.s3mo-menu{display:flex;flex-direction:column;border-top:1px solid #E3E9EF;background:#fff}
.s3mo-menu button,.s3mo-menu a{display:block;width:100%;text-align:right;padding:11px 13px;font-family:inherit;font-size:12px;font-weight:800;color:#213547;background:#fff;border:0;text-decoration:none}
.s3mo-menu>*+*{border-top:1px solid #E3E9EF}
.s3-ph{direction:ltr;unicode-bidi:isolate;white-space:nowrap}
.s3-mo-head{display:flex;align-items:center;gap:8px}
.s3-mo-head h1{margin:0}
.s3mo-shopchip{margin-inline-start:auto;display:inline-flex;align-items:center;gap:5px;font-size:11px;font-weight:900;padding:4px 10px;border-radius:20px;background:#E8F5EC;color:#1E7A3C;white-space:nowrap}
.s3mo-shopchip.off{background:#F1F4F7;color:#6B7A88}
.s3mo-nm small{display:inline-flex;gap:3px;direction:ltr;unicode-bidi:isolate;font-size:10.5px;font-weight:700;color:#84909D;white-space:nowrap}
.app.dark .s3mo-card{background:#0E2233;border-color:#1E3A52}
.app.dark .s3mo-nm b,.app.dark .s3mo-done-row b,.app.dark .s3mo-tot>b{color:#F5F7FA}
.app.dark .s3mo-addr{background:#12293C;border-color:#1E3A52}
"""
    CSS.write_text(c,encoding='utf-8')
print('merchant orders 352: done')
