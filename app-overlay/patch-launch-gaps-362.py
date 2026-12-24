# 362: شكاوى الأدمن + سرعة «طلباتي» عند المندوب
# ١) تبويب «الشكاوى» في لوحة الأدمن: كل شكاوى العملاء + رد الإدارة (admin_reply) + الحالة
# ٢) «طلباتي» عند المندوب بقت بتجيب طلباته هو والطلبات المتاحة بس بدل آخر ١٠٠ طلب لكل المنصة
from pathlib import Path

APP = Path('src/App.tsx')
MARK = 's3-admin-complaints-362'

s = APP.read_text(encoding='utf-8')
if MARK in s:
    print('362: already applied')
    raise SystemExit(0)

# ١) تابات الأدمن
old_tabs = "admin:['overview','orders','ads','partners','users','providers','settings']"
new_tabs = "admin:['overview','orders','complaints','ads','partners','users','providers','settings']"
if old_tabs not in s:
    raise SystemExit('362: admin tabs anchor not found')
s = s.replace(old_tabs, new_tabs, 1)

# ٢) شريط الأدمن
old_nav = "['settings','الإعدادات',Settings],['ads','الإعلانات',Megaphone]];"
new_nav = "['complaints','الشكاوى',MessageCircle],['settings','الإعدادات',Settings],['ads','الإعلانات',Megaphone]];"
if old_nav not in s:
    raise SystemExit('362: admin nav anchor not found')
s = s.replace(old_nav, new_nav, 1)

# ٣) حالة ودوال الشكاوى (بتتضاف قبل كود 361 عشان الترتيب يفضل ثابت)
anchor_state = " /* s3-complaint-361: نموذج شكوى بسيط للعميل"
if anchor_state not in s:
    raise SystemExit('362: state anchor not found')
logic = """ /* s3-admin-complaints-362: شكاوى العملاء للأدمن + رد الإدارة */
 const [adminTickets,setAdminTickets]=useState<any[]>([]);
 const [ticketNames,setTicketNames]=useState<Record<string,{name:string,phone:string}>>({});
 const [ticketDraft,setTicketDraft]=useState<Record<string,string>>({});
 const [ticketBusy,setTicketBusy]=useState('');
 const [ticketLoad,setTicketLoad]=useState<'idle'|'loading'|'ready'|'error'>('idle');
 const loadTickets=async()=>{
  if(!backendReady||!supabase)return;
  setTicketLoad('loading');
  try{
   const {data,error}=await supabase.from('support_tickets').select('id,customer_id,order_id,subject,message,status,created_at,admin_reply,replied_at').order('created_at',{ascending:false}).limit(100);
   if(error){setTicketLoad('error');notifyE('تعذر تحميل الشكاوى. '+sareeErr(error));return;}
   const rows=s3arr<any>(data);setAdminTickets(rows);setTicketLoad('ready');
   const ids=[...new Set(rows.map((r:any)=>String(r.customer_id||'')).filter(Boolean))];
   if(ids.length){
    const pr=await supabase.from('profiles').select('id,full_name,phone').in('id',ids);
    const map:Record<string,{name:string,phone:string}>={};
    s3arr<any>(pr.data).forEach((p:any)=>{map[String(p.id)]={name:String(p.full_name||''),phone:String(p.phone||'')}});
    setTicketNames(map);
   }
  }catch{setTicketLoad('error');notifyE('تعذر تحميل الشكاوى. جرّب تاني.');}
 };
 const sendTicketReply=async(t:any)=>{
  const text=String(ticketDraft[t.id]??'').trim();
  if(text.length<3){notify('اكتب الرد الأول');return;}
  if(!backendReady||!supabase){notify('الخدمة غير متاحة');return;}
  setTicketBusy(String(t.id));
  try{
   const {error}=await supabase.from('support_tickets').update({admin_reply:text,replied_at:new Date().toISOString(),status:'resolved'}).eq('id',t.id);
   if(error){notifyE('تعذر إرسال الرد. '+sareeErr(error));return;}
   setAdminTickets(v=>v.map((x:any)=>String(x.id)===String(t.id)?{...x,admin_reply:text,replied_at:new Date().toISOString(),status:'resolved'}:x));
   setTicketDraft(d=>({...d,[t.id]:''}));
   notify('تم إرسال الرد للعميل');
  }catch{notifyE('تعذر إرسال الرد. جرّب تاني.');}finally{setTicketBusy('');}
 };
 useEffect(()=>{if(role==='admin'&&tab==='complaints'&&ticketLoad==='idle'){void loadTickets();}},[role,tab,ticketLoad]);
""" + anchor_state
s = s.replace(anchor_state, logic, 1)

# ٤) شاشة الشكاوى قبل شاشة دعم العميل
anchor_screen = "{role==='customer'&&tab==='support'&&<>"
if anchor_screen not in s:
    raise SystemExit('362: support screen anchor not found')
screen = """{role==='admin'&&tab==='complaints'&&<section className="panel saree-admin-tickets" dir="rtl"><div className="section-title"><h2>شكاوى العملاء</h2><button className="outline" onClick={()=>{setTicketLoad('idle');void loadTickets();}}>تحديث</button></div>{ticketLoad==='loading'&&<p className="muted">بنجيب الشكاوى…</p>}{ticketLoad==='error'&&<p className="muted">تعذر تحميل الشكاوى. اضغط «تحديث».</p>}{ticketLoad==='ready'&&adminTickets.length===0&&<p className="muted">مفيش شكاوى واردة دلوقتي.</p>}{adminTickets.map((t:any)=>{const who=ticketNames[String(t.customer_id)]||{name:'',phone:''};return <article className="saree-admin-ticket" key={t.id}><div className="saree-ticket-head"><b>{t.subject||'شكوى'}</b><span className={'status'+(t.status==='resolved'?' success':'')+(t.status==='in_progress'?' ticket-progress':'')}>{({open:'مفتوحة',in_progress:'قيد المتابعة',resolved:'تم الحل',closed:'مغلقة'} as any)[t.status]||'مفتوحة'}</span></div><p className="saree-admin-ticket-who"><b>{who.name||'عميل'}</b>{who.phone?<><span> · </span><bdi dir="ltr" className="s3-ltr">{who.phone}</bdi></>:null}</p><p className="saree-admin-ticket-when">{new Date(t.created_at).toLocaleString('ar-EG')}</p><p className="saree-admin-ticket-msg">{t.message}</p>{t.admin_reply?<div className="admin-reply"><b>رد الإدارة</b><p>{t.admin_reply}</p></div>:null}<label className="saree-admin-ticket-reply">الرد على العميل<textarea value={ticketDraft[t.id]??''} onChange={e=>setTicketDraft(d=>({...d,[t.id]:e.target.value}))} placeholder="اكتب ردك للعميل…"/></label><button className="primary" disabled={ticketBusy===String(t.id)} onClick={()=>void sendTicketReply(t)}>{ticketBusy===String(t.id)?'جاري الإرسال…':'إرسال الرد'}</button></article>})}</section>}
 """ + anchor_screen
s = s.replace(anchor_screen, screen, 1)

# ٥) استعلام الطلبات: نطاق حسب الدور بدل آخر ١٠٠ طلب للمنصة كلها
old_q = "const qOrders=()=>supabase!.from('orders').select(cols(!S3_NO_ROUTED_COL,!S3_NO_DELIVERY_AT)).order('created_at',{ascending:false}).limit(100);"
new_q = ("/* s3-admin-complaints-362: المندوب بيجيب طلباته + المتاح بس، والتاجر بيجيب طلبات متجره بس — أسرع وأخف */\n"
         "const qOrders=()=>{const sel=cols(!S3_NO_ROUTED_COL,!S3_NO_DELIVERY_AT);let q=supabase!.from('orders').select(sel).order('created_at',{ascending:false});"
         "if(role==='driver'&&currentUserId)return q.or(`courier_id.eq.${currentUserId},and(status.eq.ready_for_pickup,courier_id.is.null)`).limit(60);"
         "if(role==='merchant'&&merchantIds.length)return q.in('merchant_id',merchantIds).limit(100);"
         "return q.limit(100);};")
if old_q not in s:
    raise SystemExit('362: orders query anchor not found')
s = s.replace(old_q, new_q, 1)

APP.write_text(s, encoding='utf-8')

CSS = Path('src/style.css')
c = CSS.read_text(encoding='utf-8')
if MARK not in c:
    c += """
/* s3-admin-complaints-362: شكاوى العملاء في لوحة الأدمن */
.saree-admin-tickets{padding:18px}
.saree-admin-ticket{background:#fff;border:1px solid #E3E8EF;border-radius:18px;padding:14px;margin:12px 0;display:flex;flex-direction:column;gap:8px}
.saree-admin-ticket-who{color:#3C4A57;font-size:13.5px;margin:0;display:flex;align-items:center;gap:4px;flex-wrap:wrap}
.saree-admin-ticket-when{color:#84909D;font-size:12px;margin:0}
.saree-admin-ticket-msg{margin:0;overflow-wrap:anywhere;line-height:1.7}
.saree-admin-ticket-reply{display:flex;flex-direction:column;gap:6px;font-weight:700;color:#031D33}
.saree-admin-ticket-reply textarea{width:100%;min-height:70px;padding:12px;border:1px solid #E3E8EF;border-radius:14px;font:inherit;background:#fff;color:#031D33}
.app.dark .saree-admin-ticket{background:var(--card,#101820);border-color:var(--line)}
.app.dark .saree-admin-ticket-who{color:var(--ink)}
.app.dark .saree-admin-ticket-reply,.app.dark .saree-admin-ticket-reply textarea{color:var(--ink)}
.app.dark .saree-admin-ticket-reply textarea{background:var(--card,#101820);border-color:var(--line)}
"""
    CSS.write_text(c, encoding='utf-8')
print('362: done')
