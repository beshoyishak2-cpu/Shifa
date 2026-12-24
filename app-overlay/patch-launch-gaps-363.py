# 363: إشعار «شكوى جديدة» يفتح تبويب «الشكاوى» في الأدمن (deep link)
# ١) دالة مساعدة بتتعرف على إشعارات الشكاوى (kind=ticket أو العنوان فيه «شكوى»)
# ٢) الضغط على الإشعار جوه التطبيق بيوجّه: الأدمن → تبويب الشكاوى · العميل → الدعم · التاجر/المندوب → حسابهم
# ٣) إشعار الموبايل (push) بيودّي نفس المكان بدل ما يفتح الإشعارات
from pathlib import Path

APP = Path('src/App.tsx')
MOB = Path('src/lib/mobile.ts')
MARK = 's3-ticket-notif-363'

a = APP.read_text(encoding='utf-8')
if MARK in a:
    print('363: already applied')
    raise SystemExit(0)

# ---------- mobile.ts: نمرّر بيانات الإشعار كاملة للـhandler ----------
m = MOB.read_text(encoding='utf-8')
old_m = """      const data = (action && action.notification && action.notification.data) || {};
      const id = data.order_id || data.orderId || '';
      if (id) handler(String(id));"""
new_m = """      const data = (action && action.notification && action.notification.data) || {};
      const id = data.order_id || data.orderId || '';
      /* s3-ticket-notif-363: بنمرّر البيانات كمان عشان إشعارات الشكاوى تعرف توجّه صح */
      if (id || data.kind || data.title) handler(String(id || ''), data);"""
if old_m not in m:
    raise SystemExit('363: mobile.ts anchor not found')
m = m.replace(old_m, new_m, 1)
m = m.replace("export async function onPushTap(handler: (orderId: string) => void) {",
              "export async function onPushTap(handler: (orderId: string, data?: any) => void) {", 1)
MOB.write_text(m, encoding='utf-8')

# ---------- App.tsx ----------
# ١) دالة التعرف + مستمع التوجيه (قبل كود 362)
anchor = " /* s3-admin-complaints-362: شكاوى العملاء للأدمن + رد الإدارة */"
if anchor not in a:
    raise SystemExit('363: helper anchor not found')
helper = """ /* s3-ticket-notif-363: إشعارات الشكاوى لازم تفتح مكان الشكاوى مش صفحة الإشعارات */
 const isTicketNotif=(n:any)=>String(n?.kind||'')==='ticket'||/شكوى|شكاوى/.test(String(n?.title||''));
 useEffect(()=>{const h=()=>{if(role==='admin'){setTab('complaints');setTicketLoad('idle');void loadTickets();}else if(role==='customer'){setTab('support');}else{setTab('profile');}};window.addEventListener('saree3:open-complaints',h);return()=>window.removeEventListener('saree3:open-complaints',h)},[role,tab]);
""" + anchor
a = a.replace(anchor, helper, 1)

# ٢) الضغط على إشعار جوه التطبيق
old_open = "const openNotif=(n:any)=>{\n   const id=String((n&&n.order_id)||'');\n   setModal('');"
new_open = "const openNotif=(n:any)=>{\n   /* s3-ticket-notif-363: إشعار شكوى → مكان الشكاوى */\n   if(isTicketNotif(n)){setModal('');window.dispatchEvent(new Event('saree3:open-complaints'));return;}\n   const id=String((n&&n.order_id)||'');\n   setModal('');"
if old_open not in a:
    raise SystemExit('363: openNotif anchor not found')
a = a.replace(old_open, new_open, 1)

# ٣) صف الإشعار يبقى قابل للضغط لو شكوى
old_row = "(notifFresh.includes(n.id)?' fresh':'')+(n.order_id?' tap':'')"
new_row = "(notifFresh.includes(n.id)?' fresh':'')+((n.order_id||isTicketNotif(n))?' tap':'')"
if old_row not in a:
    raise SystemExit('363: row class anchor not found')
a = a.replace(old_row, new_row, 1)
old_role = "role={n.order_id?'button':undefined} tabIndex={n.order_id?0:undefined}"
new_role = "role={(n.order_id||isTicketNotif(n))?'button':undefined} tabIndex={(n.order_id||isTicketNotif(n))?0:undefined}"
if old_role not in a:
    raise SystemExit('363: row role anchor not found')
a = a.replace(old_role, new_role, 1)
old_key = "if(n.order_id&&(e.key==='Enter'||e.key===' '))"
new_key = "if((n.order_id||isTicketNotif(n))&&(e.key==='Enter'||e.key===' '))"
if old_key not in a:
    raise SystemExit('363: row keydown anchor not found')
a = a.replace(old_key, new_key, 1)
old_go = "{n.order_id&&<span className=\"saree-notif-go\" aria-hidden>‹</span>}"
new_go = "{(n.order_id||isTicketNotif(n))&&<span className=\"saree-notif-go\" aria-hidden>‹</span>}"
if old_go not in a:
    raise SystemExit('363: row chevron anchor not found')
a = a.replace(old_go, new_go, 1)

# ٤) إشعار الموبايل
old_push = "useEffect(()=>{void onPushTap(id=>{const o=ordersRef.current.find(x=>x.id===id);if(o){setTrackingOrder(o);setModal('tracking');return}pendingOrderRef.current=id})},[]);"
new_push = ("useEffect(()=>{void onPushTap((id,data)=>{"
            "/* s3-ticket-notif-363: ضغطة على إشعار شكوى بتفتح مكان الشكاوى */"
            "if(data&&(String(data.kind||'')==='ticket'||/شكوى|شكاوى/.test(String(data.title||'')))){window.dispatchEvent(new Event('saree3:open-complaints'));return;}"
            "const o=ordersRef.current.find(x=>x.id===id);if(o){setTrackingOrder(o);setModal('tracking');return}pendingOrderRef.current=id})},[]);")
if old_push not in a:
    raise SystemExit('363: push tap anchor not found')
a = a.replace(old_push, new_push, 1)

APP.write_text(a, encoding='utf-8')
print('363: done')
