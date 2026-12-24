# 364: كل صفحات الأدمن — شيل زرار «تحديث» والتحديث بالسحب لتحت
# ١) شاشة الشكاوى: الزرار النصي بيتشال
# ٢) السحب لتحت في أي صفحة أدمن بيعيد تحميل بياناتها فعلًا:
#    الطلبات + الكتالوج + الإشعارات (المستوى العام)، وبيزود adminTick اللي بيجيب المستخدمين/التجار/المناديب/الأطباء،
#    وبيعيد تركيب مكوّنات الإعلانات/الإعدادات/المناطق/الأطباء عشان تجيب بياناتها من جديد، وبيجيب الشكاوى في تبويبها
from pathlib import Path

APP = Path('src/App.tsx')
MARK = 's3-pull-tickets-364'

a = APP.read_text(encoding='utf-8')
if MARK in a:
    print('364: already applied')
    raise SystemExit(0)

# ١) شيل زرار «تحديث» من شاشة الشكاوى
old_head = """<div className="section-title"><h2>شكاوى العملاء</h2><button className="outline" onClick={()=>{setTicketLoad('idle');void loadTickets();}}>تحديث</button></div>"""
new_head = """<div className="section-title"><h2>شكاوى العملاء</h2></div>{/* s3-pull-tickets-364: التحديث بقى بالسحب لتحت زي باقي التطبيق */}"""
if old_head not in a:
    raise SystemExit('364: header anchor not found')
a = a.replace(old_head, new_head, 1)

# ٢) تسجيل صفحات الأدمن في التحديث بالسحب
anchor = " useEffect(()=>{if(role==='admin'&&tab==='complaints'&&ticketLoad==='idle'){void loadTickets();}},[role,tab,ticketLoad]);"
if anchor not in a:
    raise SystemExit('364: tickets effect anchor not found')
pull = anchor + """
 /* s3-pull-tickets-364: السحب لتحت في أي صفحة أدمن بيعيد تحميل بياناتها */
 useEffect(()=>{if(!backendReady||!supabase||role!=='admin')return;return onSoftRefresh(()=>{setAdminTick(v=>v+1);const jobs:Promise<any>[]=[refreshOrders().then((x:any)=>x!==false).catch(()=>false)];if(tab==='complaints')jobs.push(loadTickets().then(()=>true).catch(()=>false));return Promise.all(jobs).then(r=>r.every(Boolean));});},[role,tab]);"""
a = a.replace(anchor, pull, 1)

# ٣) إعادة تركيب مكوّنات الأدمن اللي بتحمّل بياناتها بنفسها (إعلانات/إعدادات/مناطق/أطباء)
reps = [
    ('<SareeAds db={supabase} merchants={s3arr<any>(adminPartners)} notify={notify} notifyE={notifyE}/>',
     '<SareeAds key={\'s3ads-\'+adminTick} db={supabase} merchants={s3arr<any>(adminPartners)} notify={notify} notifyE={notifyE}/>'),
    ('<SareeSettings/>', '<SareeSettings key={\'s3set-\'+adminTick}/>'),
    ('<SareeCities/>', '<SareeCities key={\'s3cities-\'+adminTick}/>'),
    ('<SareeDoctorsAdmin notify={notify} notifyE={notifyE} onShifts={(d)=>void openDoctorShifts(d)}/>',
     '<SareeDoctorsAdmin key={\'s3docs-\'+adminTick} notify={notify} notifyE={notifyE} onShifts={(d)=>void openDoctorShifts(d)}/>'),
]
for old, new in reps:
    if old in a:
        a = a.replace(old, new, 1)
    else:
        print('364: skip (anchor missing):', old[:40])

APP.write_text(a, encoding='utf-8')
print('364: done')
