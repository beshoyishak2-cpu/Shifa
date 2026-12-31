#!/usr/bin/env python3
# 534: كل إشعار بيروح مكانه الصح — في جرس الإشعارات وفي الإشعار اللي على الموبايل.
# ترتيب التوجيه: الرابط المكتوب على الإشعار ← الطلب ← النوع ← العنوان ← الرئيسية.
# مسار الطلبات (عميل/تاجر/مندوب/إدارة) زي ما هو بالحرف. مفيش تغيير في قاعدة البيانات.
import pathlib
import sys

APP = pathlib.Path('src/App.tsx')
s = APP.read_text(encoding='utf-8')

ROUTER = ''' const sareeNotifGoRef = useRef<(n: any) => void>(() => {});
 /* 534: كل إشعار بيروح مكانه — نفس المسار للجرس وللإشعار اللي على الموبايل */
 const sareeNotifGo = (n: any) => {
   const link = String((n && n.link_to) || '');
   const kind = String((n && n.kind) || '');
   const title = String((n && n.title) || '');
   const oid = String((n && n.order_id) || '');
   setModal('');
   /* 1) الوجهة المكتوبة على الإشعار وقت إنشائه */
   if (link === 'carnival') { setCarnivalOpen(true); return; }
   if (link === 'rx') {
     if (role === 'merchant') { setTab('prescriptions'); return; }
     if (role === 'admin') { window.dispatchEvent(new CustomEvent('saree3:open-ops', { detail: { tab: 'receipts' } })); return; }
     setTab('my-rx');
     return;
   }
   if (link === 'doctors') { setTab('doctors'); return; }
   if (link === 'partner') {
     if (role === 'admin') { window.dispatchEvent(new CustomEvent('saree3:open-ops', { detail: { tab: 'applications' } })); return; }
     window.dispatchEvent(new CustomEvent('saree3:open-ops', { detail: { tab: 'partner' } }));
     return;
   }
   if (link === 'tickets') { window.dispatchEvent(new Event('saree3:open-complaints')); return; }
   if (link === 'courier_tasks') { setTab('overview'); return; }
   /* 2) الشكاوى */
   if (kind === 'ticket' || /شكوى|شكاوى/.test(title)) { window.dispatchEvent(new Event('saree3:open-complaints')); return; }
   /* 3) الطلبات والمشاوير: الطلب نفسه */
   if (oid) {
     if (role === 'driver') {
       setTab('orders');
       void refreshOrders();
       window.setTimeout(() => { try { const el = document.querySelector('[data-oid="' + oid + '"]'); if (el) { el.scrollIntoView({ behavior: 'smooth', block: 'center' }); el.classList.add('saree-notif-flash'); window.setTimeout(() => { try { el.classList.remove('saree-notif-flash') } catch { /* ignore */ } }, 2400); } else notify('الطلب ده مش في مهامك دلوقتي — دي قايمة مهامك'); } catch { /* ignore */ } }, 900);
       return;
     }
     const o = orders.find((x: Order) => String(x.id) === oid);
     if (o) { setTrackingOrder(o); setModal('tracking'); return; }
     pendingOrderRef.current = oid;
     setTab('orders');
     void refreshOrders();
     window.setTimeout(() => { if (pendingOrderRef.current === oid) { pendingOrderRef.current = ''; notify('الطلب ده مش في طلباتك الحالية — فتحنا لك قائمة طلباتك'); } }, 5000);
     return;
   }
   /* 4) الصيدلية والروشتات */
   if (kind === 'rx' || /صيدلي|روشت/.test(title)) {
     if (role === 'merchant') { setTab('prescriptions'); return; }
     if (role === 'admin') { window.dispatchEvent(new CustomEvent('saree3:open-ops', { detail: { tab: 'receipts' } })); return; }
     setTab('my-rx');
     return;
   }
   /* 5) حجوزات الأطباء */
   if (/حجز|عياد|طبيب|دكتور/.test(title)) { setTab('doctors'); return; }
   /* 6) طلبات الشراكة */
   if (/شراكة|انضمام/.test(title)) {
     if (role === 'admin') { window.dispatchEvent(new CustomEvent('saree3:open-ops', { detail: { tab: 'applications' } })); return; }
     window.dispatchEvent(new CustomEvent('saree3:open-ops', { detail: { tab: 'partner' } }));
     return;
   }
   /* 7) تنبيهات الإدارة على الطلبات */
   if (role === 'admin' && (kind === 'admin' || kind === 'stale_order')) { setTab('orders'); return; }
   /* 8) أي نوع مش معروف: الرئيسية */
   setTab('home');
 };
 sareeNotifGoRef.current = sareeNotifGo;
 const openNotif = (n: any) => { sareeNotifGo(n); };
'''

i = s.index(' const openNotif=(n:any)=>{')
j = s.index(' const openNotifs=()=>{')
if 'sareeNotifGo' in s[i:j]:
    print('patch-534: router already present')
else:
    s = s[:i] + ROUTER + s[j:]

# ضغطة الإشعار على الموبايل: نفس المسار، وبنقرا الصف لو البيانات ناقصة
k = s.index('useEffect(()=>{void onPushTap((id,data)=>{')
m = s.index('\n', k)
old_line = s[k:m]
if 'sareeNotifGoRef.current' in old_line:
    print('patch-534: push tap already routed')
else:
    new_line = ("useEffect(()=>{void onPushTap((id,data)=>{const base:any={title:(data&&data.title)||'',kind:(data&&data.kind)||'',link_to:(data&&data.link_to)||'',order_id:id||''};"
                "const nid=data&&data.notification_id?String(data.notification_id):'';"
                "if(nid&&supabase){void supabase.from('saree_notifications').select('title,kind,order_id,link_to').eq('id',nid).maybeSingle()"
                ".then((r:any)=>{sareeNotifGoRef.current(r&&r.data?r.data:base)},()=>{sareeNotifGoRef.current(base)})}else{sareeNotifGoRef.current(base)}})},[]);")
    s = s[:k] + new_line + s[m:]

APP.write_text(s, encoding='utf-8')
print('patch-534: ok')
