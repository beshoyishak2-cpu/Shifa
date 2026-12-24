# 361: إصلاحات فحص بناء ٢٩٤ (٤ حاجات + ٢ إضافيين)
# ١) «عناويني» للزائر: عنوان الشاشة بقى واضح «مش مسجل الدخول» بدل «مفيش عناوين» + دعوة صريحة لتسجيل الدخول
# ٢) «الإبلاغ عن مشكلة» بقى بيفتح نموذج شكوى بسيط للعميل (نوع المشكلة + وصف + إرسال) بيروح لنفس جدول support_tickets
# ٣) شاشة «سجل المشاكل» التقنية (تشخيص التشغيل / رابط قاعدة البيانات / اسم الدالة / معرّف المدينة) اتشالت من مسار العميل
# ٤) الزائر بقى بيشوف «زائر · لسه مسجلش الدخول» بدل «عميل تجريبي» ورقم موبايل وهمي
# ٥) نداء saree_expire_offers مبقاش بيتنادى من غير جلسة (كان بيرجع 401 على كل تحميل)
# ٦) عزل اتجاه النصوص اللاتينية (روابط/أكواد) جوه الشاشات العربية بدل ما تطلع مقلوبة
from pathlib import Path

APP = Path('src/App.tsx')
CSS = Path('src/style.css')
ADDR = Path('src/SareeAddresses.tsx')
OFFERS = Path('src/SareeOffers.tsx')

MARK = 's3-complaint-361'

# ---------- App.tsx ----------
s = APP.read_text(encoding='utf-8')
if MARK in s:
    print('361: App.tsx already applied')
else:
    # ١) رأس البروفايل: حالة الزائر واضحة بدل «عميل تجريبي» + رقم وهمي
    old_head = ('<div className="saree-profile-head"><span className="saree-avatar">{(customer.name||\'ضيف\').trim().slice(0,1)||\'ض\'}</span>'
                '<div className="saree-profile-id"><h1>{customer.name||\'ضيف سريع\'}</h1>'
                '<p><bdi dir="ltr" className="s3-ph">{customer.phone||\'بدون رقم\'}</bdi> · {cityName()}</p>')
    new_head = ('{/* s3-complaint-361: الزائر بيشوف حالة «مش مسجل الدخول» بدل بيانات وهمية */}'
                '<div className="saree-profile-head"><span className="saree-avatar">{signedInPhone?((customer.name||\'عميل\').trim().slice(0,1)||\'ع\'):\'ز\'}</span>'
                '<div className="saree-profile-id"><h1>{signedInPhone?(customer.name||\'عميل\'):\'زائر\'}</h1>'
                '<p>{signedInPhone?<><bdi dir="ltr" className="s3-ph">{customer.phone||\'بدون رقم\'}</bdi> · {cityName()}</>:<>لسه مسجلش الدخول · {cityName()}</>}</p>')
    if old_head not in s:
        raise SystemExit('361: profile head anchor not found')
    s = s.replace(old_head, new_head, 1)

    # ٢) صف «الإبلاغ عن مشكلة» يفتح نموذج الشكوى مش السجل التقني
    old_row = '<button className="saree-menu-row" onClick={()=>setTab(\'issue-log\')}><span className="saree-menu-ico"><Bug size={18}/></span><b>الإبلاغ عن مشكلة</b>'
    new_row = '<button className="saree-menu-row" onClick={()=>setTab(\'complaint\')}><span className="saree-menu-ico"><Bug size={18}/></span><b>الإبلاغ عن مشكلة</b>'
    if old_row not in s:
        raise SystemExit('361: issue row anchor not found')
    s = s.replace(old_row, new_row, 1)

    # ٢ب) رأس البروفايل: سطر الدور مش مكرر للزائر (اللي فوقه بيقول «لسه مسجلش الدخول»)
    old_role = "<p className=\"saree-role-label\">{signedInPhone?'مسجل كـ: عميل':'غير مسجل الدخول'}</p>"
    new_role = "{signedInPhone?<p className=\"saree-role-label\">مسجل كـ: عميل</p>:null}"
    if old_role not in s:
        raise SystemExit('361: role label anchor not found')
    s = s.replace(old_role, new_role, 1)

    # ٣) تابات العميل: «complaint» بدل «issue-log» (السجل التقني مش مسار عميل)
    old_tabs = "customer:['home','search','cart','orders','errand','prescription','my-rx','doctors','support','referral','profile','wallet','issue-log']"
    new_tabs = "customer:['home','search','cart','orders','errand','prescription','my-rx','doctors','support','referral','profile','wallet','complaint']"
    if old_tabs not in s:
        raise SystemExit('361: S3_TABS anchor not found')
    s = s.replace(old_tabs, new_tabs, 1)

    # ٤) شاشة السجل التقني تفضل للتجار/المناديب/الأدمن بس
    old_log = "{tab==='issue-log'&&<section className=\"panel saree-issue-page\" dir=\"rtl\">"
    new_log = "{tab==='issue-log'&&role!=='customer'&&<section className=\"panel saree-issue-page\" dir=\"rtl\">"
    if old_log not in s:
        raise SystemExit('361: issue-log gate anchor not found')
    s = s.replace(old_log, new_log, 1)

    # ٥) عزل اتجاه معرّف المدينة / رسالة الخطأ / آخر مشكلة
    old_cid = "<p>المدينة الافتراضية: {areasDbg.cid?String(areasDbg.cid).slice(0,8):'فاضية'} · بناء: {arNum(SAREE_BUILD_TAG)}</p>"
    new_cid = "<p>المدينة الافتراضية: {areasDbg.cid?<bdi className=\"s3-ltr\">{String(areasDbg.cid).slice(0,8)}</bdi>:'فاضية'} · بناء: {arNum(SAREE_BUILD_TAG)}</p>"
    if old_cid not in s:
        raise SystemExit('361: cid anchor not found')
    s = s.replace(old_cid, new_cid, 1)

    old_err = "<p>خطأ المناطق: {areasDbg.err||areasDiag||'مفيش'}</p>"
    new_err = "<p>خطأ المناطق: {(areasDbg.err||areasDiag)?<bdi className=\"s3-ltr\">{areasDbg.err||areasDiag}</bdi>:'مفيش'}</p>"
    if old_err not in s:
        raise SystemExit('361: areas error anchor not found')
    s = s.replace(old_err, new_err, 1)

    old_last = "<p>آخر مشكلة: {String((issueLog[0] as any)?.message||'مفيش')}</p>"
    new_last = "<p>آخر مشكلة: {issueLog.length?<bdi className=\"s3-ltr\">{String((issueLog[0] as any)?.message||'')}</bdi>:'مفيش'}</p>"
    if old_last not in s:
        raise SystemExit('361: last issue anchor not found')
    s = s.replace(old_last, new_last, 1)

    # ٦) حالة + دالة إرسال الشكوى
    anchor_ticket = "notify('تم إرسال الشكوى إلى فريق الدعم');};"
    if anchor_ticket not in s:
        raise SystemExit('361: submitSupportTicket anchor not found')
    complaint_logic = anchor_ticket + """
 /* s3-complaint-361: نموذج شكوى بسيط للعميل — بيروح لنفس جدول الشكاوى support_tickets */
 const [complaintKind,setComplaintKind]=useState('مشكلة في طلب');
 const [complaintText,setComplaintText]=useState('');
 const [complaintBusy,setComplaintBusy]=useState(false);
 const sendComplaint=async()=>{
  const text=complaintText.trim();
  if(text.length<10){notify('اكتب وصف للمشكلة (١٠ حروف على الأقل)');return;}
  if(!backendReady||!supabase||!currentUserId||!signedInPhone){notify('سجّل دخولك الأول عشان نبعت الشكوى');requireLogin(()=>void sendComplaint());return;}
  setComplaintBusy(true);
  try{
   const {error}=await supabase.from('support_tickets').insert({customer_id:currentUserId,subject:'شكوى: '+complaintKind,message:text,order_id:null});
   if(error){notifyE('تعذر إرسال الشكوى. '+sareeErr(error));return;}
   setComplaintText('');notify('تم إرسال شكوتك — فريق الدعم هيتواصل معاك');setTab('profile');
  }catch{notifyE('تعذر إرسال الشكوى. جرّب تاني.');}finally{setComplaintBusy(false);}
 };"""
    s = s.replace(anchor_ticket, complaint_logic, 1)

    # ٧) شاشة الشكوى نفسها قبل شاشة الدعم
    anchor_support = "{role==='customer'&&tab==='support'&&<>"
    if anchor_support not in s:
        raise SystemExit('361: support screen anchor not found')
    complaint_screen = """{role==='customer'&&tab==='complaint'&&<section className="panel saree-complaint-page" dir="rtl"><div className="section-title"><h2>الإبلاغ عن مشكلة</h2><button className="outline" onClick={()=>setTab('profile')}>رجوع</button></div>{(!currentUserId||!signedInPhone)?<div className="saree-complaint-login"><b>سجّل دخولك الأول</b><small>عشان نبعت شكوتك ونتابعها معاك على حسابك.</small><button className="primary" onClick={()=>{notify('سجّل دخولك عشان تبعت الشكوى');requireLogin(()=>{})}}>تسجيل الدخول</button></div>:<div className="saree-complaint-form"><label>نوع المشكلة<select value={complaintKind} onChange={e=>setComplaintKind(e.target.value)}>{['مشكلة في طلب','مشكلة في التوصيل','مشكلة في الدفع','مشكلة في الحساب','حاجة تانية'].map(k=><option key={k} value={k}>{k}</option>)}</select></label><label>اكتب المشكلة بالتفصيل<textarea className="saree-item-notes" value={complaintText} onChange={e=>setComplaintText(e.target.value)} placeholder="قولّنا إيه اللي حصل…"/></label><button className="saree-add-btn" disabled={complaintBusy} onClick={()=>void sendComplaint()}>{complaintBusy?'جاري الإرسال…':'إرسال الشكوى'}</button><small className="muted">الشكوى بتروح لفريق الدعم وبنرد عليك في «الدعم والمساعدة».</small></div>}</section>}
 """ + anchor_support
    s = s.replace(anchor_support, complaint_screen, 1)
    APP.write_text(s, encoding='utf-8')
    print('361: App.tsx patched')

# ---------- SareeAddresses.tsx ----------
a = ADDR.read_text(encoding='utf-8')
if MARK in a:
    print('361: SareeAddresses.tsx already applied')
else:
    old_t = "const title = rows.length === 1 ? 'عنوان واحد' : rows.length === 2 ? 'عنوانين' : rows.length ? arCount(rows.length) : 'مفيش عناوين';"
    new_t = "/* s3-complaint-361: الزائر يشوف حالة واضحة بدل «مفيش عناوين» */\n  const title = !signedIn ? 'مش مسجل الدخول' : rows.length === 1 ? 'عنوان واحد' : rows.length === 2 ? 'عنوانين' : rows.length ? arCount(rows.length) : 'مفيش عناوين';"
    if old_t not in a:
        raise SystemExit('361: addresses title anchor not found')
    a = a.replace(old_t, new_t, 1)
    old_sub = '<p className="s3ad-sub">اختار العنوان الافتراضي، وهو اللي بيتحط لوحده في الشيك أوت.</p>'
    new_sub = '{signedIn?<p className="s3ad-sub">اختار العنوان الافتراضي، وهو اللي بيتحط لوحده في الشيك أوت.</p>:null}'
    if old_sub not in a:
        raise SystemExit('361: addresses sub anchor not found')
    a = a.replace(old_sub, new_sub, 1)
    old_note = '<div className="s3ad-note">العنوان اللي عليه «الافتراضي» هو اللي بيتحط لوحده وقت الطلب — وتقدر تغيّره من «تعديل».</div>'
    new_note = '{signedIn?<div className="s3ad-note">العنوان اللي عليه «الافتراضي» هو اللي بيتحط لوحده وقت الطلب — وتقدر تغيّره من «تعديل».</div>:null}'
    if old_note not in a:
        raise SystemExit('361: addresses note anchor not found')
    a = a.replace(old_note, new_note, 1)
    ADDR.write_text(a, encoding='utf-8')
    print('361: SareeAddresses.tsx patched')

# ---------- SareeOffers.tsx ----------
o = OFFERS.read_text(encoding='utf-8')
if MARK in o:
    print('361: SareeOffers.tsx already applied')
else:
    old_rpc = "try { await supabase!.rpc('saree_expire_offers'); } catch { /* optional */ }"
    new_rpc = "/* s3-complaint-361: الدالة ممنوحة لـauthenticated بس — من غير جلسة بترجع 401، فمنندهاش غير بعد تسجيل الدخول */\n      try { const ss = await supabase!.auth.getSession(); if (ss?.data?.session) { const er = await supabase!.rpc('saree_expire_offers'); void (er as any)?.error; } } catch { /* optional */ }"
    if old_rpc not in o:
        raise SystemExit('361: offers rpc anchor not found')
    o = o.replace(old_rpc, new_rpc, 1)
    OFFERS.write_text(o, encoding='utf-8')
    print('361: SareeOffers.tsx patched')

# ---------- style.css ----------
c = CSS.read_text(encoding='utf-8')
if MARK in c:
    print('361: style.css already applied')
else:
    c += """
/* s3-complaint-361: نموذج شكوى العميل + عزل اتجاه النصوص اللاتينية جوه الشاشات العربية */
.saree-complaint-page{padding:18px}
.saree-complaint-form{display:flex;flex-direction:column;gap:12px;margin-top:10px}
.saree-complaint-form label{display:flex;flex-direction:column;gap:6px;font-weight:700;color:#031D33}
.saree-complaint-form select,.saree-complaint-form textarea{width:100%;padding:12px;border:1px solid #E3E8EF;border-radius:14px;font:inherit;background:#fff;color:#031D33;text-align:start}
.saree-complaint-login{display:flex;flex-direction:column;align-items:center;gap:10px;text-align:center;background:#fff;border:1px solid #E3E8EF;border-radius:18px;padding:22px 16px;margin-top:10px}
.saree-complaint-login b{font-size:17px}
.saree-complaint-login small{color:#84909D;line-height:1.6}
.s3-ltr{unicode-bidi:isolate;direction:ltr;display:inline-block;max-width:100%;overflow-wrap:anywhere;text-align:left}
.saree-diag p,.saree-diag bdi{overflow-wrap:anywhere}
.app.dark .saree-complaint-form label,.app.dark .saree-complaint-form select,.app.dark .saree-complaint-form textarea{color:var(--ink)}
.app.dark .saree-complaint-form select,.app.dark .saree-complaint-form textarea,.app.dark .saree-complaint-login{background:var(--card,#101820);border-color:var(--line)}
"""
    CSS.write_text(c, encoding='utf-8')
    print('361: style.css patched')

print('361: done')
