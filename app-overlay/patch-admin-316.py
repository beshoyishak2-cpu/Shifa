import io
def rd(p): return io.open(p, encoding='utf-8').read()
def wr(p, s): io.open(p, 'w', encoding='utf-8').write(s)
def rep(s, old, new, n=1):
    assert s.count(old) == n, ('anchor', old[:70], s.count(old))
    return s.replace(old, new)

# ================= Operations panel: one full-screen admin dashboard =================
p = 'src/SareeOperationsPanel.tsx'
s = rd(p)
s = rep(s, "panel: { width: 'min(470px, calc(100vw - 20px))', maxWidth: '100%', boxSizing: 'border-box', maxHeight: 'min(84dvh, 780px)', overflow: 'auto', background: '#fff', border: '1px solid #EDEFE8', borderRadius: 22, boxShadow: '0 18px 56px #052f2738' },",
        "panel: { width: '100%', maxWidth: '100%', boxSizing: 'border-box', height: '100dvh', overflow: 'auto', background: '#F7F8F5', border: 0, borderRadius: 0 },")
s = rep(s, "top: { background: '#6FCB00', color: '#fff', padding: '16px 17px',", "top: { background: '#6FCB00', color: '#fff', padding: 'calc(14px + env(safe-area-inset-top, 0px)) 17px 14px',")
s = rep(s, "body: { padding: 13, display: 'grid', gap: 13 },", "body: { padding: '14px 14px 40px', display: 'grid', gap: 13, alignContent: 'start' },")
s = rep(s, "  return <div style={styles.shell}>", "  return <div style={open ? { ...styles.shell, top: 0, left: 0, right: 0, bottom: 0, maxWidth: 'none', gap: 0, alignItems: 'stretch' } : styles.shell}>")
s = rep(s, "<b>سريع | مركز العمليات</b><div style={styles.muted}>", "<b style={{fontSize:19}}>{role === 'admin' ? 'سريع | الإدارة' : 'سريع | مركز العمليات'}</b><div style={{ ...styles.muted, color: '#ffffffd9' }}>")

# replace the flat pill row
a = s.index("        <div style={styles.row}>{btn('تحديث', () => void run(load), true)}")
b = s.index("\n", a)
new_row = r'''        {role !== 'admin' && <div style={styles.row}>{btn('تحديث', () => void run(load), true)}{role === 'customer' && btn('انضم كشريك', () => setTab(tab === 'partner' ? 'main' : 'partner'), true)}</div>}
        {role === 'admin' && tab !== 'main' && (() => {
          const MORE = ['more','finance','reports','applications','receipts','settlements','support'];
          const TITLES: any = { customers:'العملاء', drivers:'المندوبون', merchants:'التجار', orders:'الطلبات', products:'المنتجات', finance:'المدفوعات والمحافظ', reports:'التقارير', applications:'طلبات الانضمام', receipts:'إيصالات الدفع', settlements:'التوريد', support:'الشكاوى', settings:'الإعدادات', more:'المزيد' };
          return <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
            <button aria-label="رجوع" style={{ ...styles.button, background: '#fff', color: '#3E7A00', border: '1px solid #EDEFE8', width: 42, height: 42, padding: 0, fontSize: 20, borderRadius: 999 }} onClick={() => setTab(MORE.includes(tab) && tab !== 'more' ? 'more' : 'main')}>›</button>
            <b style={{ flex: 1, fontSize: 18 }}>{TITLES[tab] || ''}</b>
            {btn('تحديث', () => void run(load), true)}
          </div>;
        })()}
        {role === 'admin' && tab === 'main' && (() => {
          const today = new Date().toDateString();
          const todayOrders = adminOrders.filter(o => o.created_at && new Date(o.created_at).toDateString() === today);
          const live = adminOrders.filter(o => !['delivered','cancelled','canceled','completed','rejected'].includes(String(o.status)));
          const waiting = applications.length + receipts.length + settlements.length + supportTickets.filter(t => t.status !== 'closed' && t.status !== 'resolved' && !t.admin_reply).length;
          const stat = (n: any, l: string, hot = false) => <div style={{ ...styles.card, textAlign: 'center', padding: 12, gap: 2, background: hot ? '#F1FAD3' : '#fff' }}><strong style={{ fontSize: 26, color: '#3E7A00' }}>{n}</strong><span style={styles.muted}>{l}</span></div>;
          const tile = (icon: string, label: string, to: string, badge = 0) => <button key={to} onClick={() => setTab(to)} style={{ position: 'relative', border: '1px solid #EDEFE8', background: '#fff', borderRadius: 18, padding: '16px 6px 14px', display: 'grid', justifyItems: 'center', gap: 8, boxShadow: '0 3px 12px #123c2d08', color: '#141B0D', fontWeight: 800, fontSize: 14 }}>
            <span style={{ width: 46, height: 46, borderRadius: 14, background: '#F1FAD3', display: 'grid', placeItems: 'center', fontSize: 23 }}>{icon}</span>{label}
            {badge > 0 && <span style={{ position: 'absolute', top: 8, left: 8, minWidth: 20, height: 20, borderRadius: 10, background: '#6FCB00', color: '#fff', fontSize: 11, display: 'grid', placeItems: 'center', padding: '0 5px' }}>{badge}</span>}
          </button>;
          return <>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2,minmax(0,1fr))', gap: 10 }}>
              {stat(todayOrders.length, 'طلبات اليوم')}{stat(live.length, 'قيد التنفيذ')}{stat(waiting, 'بانتظار المراجعة', waiting > 0)}{stat(adminCustomers.length, 'العملاء')}
            </div>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3,minmax(0,1fr))', gap: 10 }}>
              {tile('📦', 'الطلبات', 'orders', live.length)}{tile('👥', 'العملاء', 'customers')}{tile('🏪', 'التجار', 'merchants')}
              {tile('🛍️', 'المنتجات', 'products')}{tile('🛵', 'المندوبون', 'drivers')}{tile('⚙️', 'الإعدادات', 'settings')}
            </div>
            <button onClick={() => setTab('more')} style={{ border: '1px solid #EDEFE8', background: '#fff', borderRadius: 16, padding: '14px 16px', display: 'flex', alignItems: 'center', justifyContent: 'space-between', fontWeight: 800, color: '#141B0D', fontSize: 15 }}><span>المزيد: المدفوعات والتقارير والشكاوى</span><span style={{ display: 'flex', gap: 8, alignItems: 'center' }}>{waiting > 0 && <span style={{ minWidth: 22, height: 22, borderRadius: 11, background: '#6FCB00', color: '#fff', fontSize: 12, display: 'grid', placeItems: 'center', padding: '0 6px' }}>{waiting}</span>}<span style={{ color: '#8A8F86', fontSize: 20 }}>‹</span></span></button>
          </>;
        })()}
        {role === 'admin' && tab === 'more' && <div style={{ display: 'grid', gap: 10 }}>{([['💳','المدفوعات والمحافظ','finance',0],['📊','التقارير','reports',0],['📝','طلبات الانضمام','applications',applications.length],['🧾','إيصالات الدفع','receipts',receipts.length],['💰','التوريد','settlements',settlements.length],['💬','الشكاوى','support',supportTickets.filter(t => !t.admin_reply).length]] as any[]).map(([i,l,to,n]) => <button key={to} onClick={() => setTab(to)} style={{ border: '1px solid #EDEFE8', background: '#fff', borderRadius: 16, padding: '13px 14px', display: 'flex', alignItems: 'center', gap: 12, fontWeight: 800, color: '#141B0D', fontSize: 15, boxShadow: '0 3px 12px #123c2d08' }}><span style={{ width: 40, height: 40, borderRadius: 12, background: '#F1FAD3', display: 'grid', placeItems: 'center', fontSize: 20 }}>{i}</span><span style={{ flex: 1, textAlign: 'right' }}>{l}</span>{n > 0 && <span style={{ minWidth: 22, height: 22, borderRadius: 11, background: '#6FCB00', color: '#fff', fontSize: 12, display: 'grid', placeItems: 'center', padding: '0 6px' }}>{n}</span>}<span style={{ color: '#8A8F86', fontSize: 20 }}>‹</span></button>)}</div>}'''
s = s[:a] + new_row + s[b:]

# advanced settings entry inside the Settings section
s = rep(s, "        {role === 'admin' && tab === 'settings' && <div style={styles.card}>\n",
 "        {role === 'admin' && tab === 'settings' && <div style={styles.card}><b>صلاحيات وتوصيل واسترجاع</b><div style={styles.row}>{([['الصلاحيات','permissions'],['مناطق التوصيل','zones'],['الاسترجاع','refunds'],['سجل العمليات','audit']] as any[]).map(([l,k]) => btn(l, () => window.dispatchEvent(new CustomEvent('saree3:open-advanced', { detail: k })), true))}</div></div>}\n        {role === 'admin' && tab === 'settings' && <div style={styles.card}>\n")
wr(p, s)


# nicer order cards: Arabic status, short id, customer name (no raw ids)
s = rd('src/SareeOperationsPanel.tsx')
old = "<b>{money(o.total)} · {o.status}</b><span>طلب: {o.id}</span><span>العميل: {o.customer_id} · المتجر: {adminMerchants.find(m=>m.id===o.merchant_id)?.name || o.merchant_id}</span><span>الدفع: {o.payment_status || 'غير محدد'} · "
new = "<b>{money(o.total)} · {({pending:'جديد',accepted:'مقبول',preparing:'قيد التجهيز',ready_for_pickup:'جاهز للاستلام',picked_up:'تم الاستلام',delivered:'تم التسليم',cancelled:'ملغي'} as any)[o.status] || o.status}</b><span style={styles.muted}>طلب رقم {String(o.id).slice(0,8)}</span><span>العميل: {adminCustomers.find(c=>c.id===o.customer_id)?.full_name || 'عميل'} · المتجر: {adminMerchants.find(m=>m.id===o.merchant_id)?.name || 'متجر'}</span><span>الدفع: {({cod:'كاش عند الاستلام',cash:'كاش عند الاستلام',paid:'مدفوع',pending:'عند الاستلام'} as any)[o.payment_status] || 'كاش عند الاستلام'} · "
assert s.count(old) == 1
s = s.replace(old, new)
wr('src/SareeOperationsPanel.tsx', s)

# ================= Advanced admin: no separate floating button, full-screen, opened from Settings =================
p = 'src/SareeAdvancedAdmin.tsx'
s = rd(p)
s = rep(s, " const say=(s:string)=>setMsg(s);\n", " const say=(s:string)=>setMsg(s);\n useEffect(()=>{const h=(e:any)=>{setTab(e?.detail||'permissions');setOpened(true);};window.addEventListener('saree3:open-advanced',h);return()=>window.removeEventListener('saree3:open-advanced',h);},[]);\n")
s = rep(s, "{!opened?<button style={css.trigger} onClick={()=>{setOpened(true);void load();}}>إدارة متقدمة</button>:<section style={css.panel}>", "{!opened?null:<section style={css.panel}>")
s = rep(s, "return <div style={css.wrap}>", "return <div style={opened?{...css.wrap,top:0,left:0,right:0,bottom:0,maxWidth:'none',background:'#F7F8F5'}:css.wrap}>")
s = rep(s, "panel:{width:'min(460px, calc(100vw - 24px))',maxHeight:'min(82dvh,760px)',overflow:'auto',background:'#fff',border:'1px solid #EDEFE8',borderRadius:22,boxShadow:'0 14px 48px #141b0d1f'}", "panel:{width:'100%',height:'100dvh',overflow:'auto',background:'#F7F8F5',border:0,borderRadius:0}")
s = rep(s, "head:{background:'#F1FAD3',padding:13,", "head:{background:'#6FCB00',color:'#fff',padding:'calc(14px + env(safe-area-inset-top, 0px)) 16px 14px',alignItems:'center',")
s = rep(s, "<b>سريع · الإدارة المتقدمة</b><div style={css.muted}>", "<b style={{fontSize:19}}>سريع | الصلاحيات والتوصيل</b><div style={{...css.muted,color:'#ffffffd9'}}>")
s = rep(s, "<button style={css.btn} onClick={()=>setOpened(false)}>إغلاق</button>", "<button style={{...css.btn,background:'#F1FAD3',color:'#3E7A00'}} onClick={()=>setOpened(false)}>رجوع</button>")
wr(p, s)

# ================= CSS: switches, customer home spacing, pull-to-refresh overlay =================
c = rd('src/style.css')
c += '''
/* ---- build 316: admin switches, tighter customer top, pull indicator as overlay ---- */
#saree-advanced-admin-root input[type=checkbox],#saree-operations-root input[type=checkbox]{-webkit-appearance:none;appearance:none;width:44px;height:26px;border-radius:99px;background:#D9DDD3;position:relative;flex:none;margin:0 0 0 8px;vertical-align:middle;border:0;transition:background .15s}
#saree-advanced-admin-root input[type=checkbox]::after,#saree-operations-root input[type=checkbox]::after{content:"";position:absolute;top:3px;right:21px;width:20px;height:20px;border-radius:50%;background:#fff;box-shadow:0 1px 3px #0003;transition:right .15s}
#saree-advanced-admin-root input[type=checkbox]:checked,#saree-operations-root input[type=checkbox]:checked{background:#6FCB00}
#saree-advanced-admin-root input[type=checkbox]:checked::after,#saree-operations-root input[type=checkbox]:checked::after{right:3px}
body:has(#saree-operations-root section) #saree-advanced-admin-root{display:block!important}
.customer-nav-enabled header{min-height:52px;padding-top:calc(6px + env(safe-area-inset-top,0px))!important;padding-bottom:2px}
.customer-nav-enabled .s3-location-bar{padding:0 16px 4px;border-bottom:0}
.customer-nav-enabled .layout{padding-top:4px}
.customer-nav-enabled #root .search,.customer-nav-enabled .search{margin:2px 0 12px}
.saree-ptr{position:fixed!important;top:calc(64px + env(safe-area-inset-top,0px));left:0;right:0;height:auto!important;z-index:60;pointer-events:none;background:transparent}
'''
wr('src/style.css', c)
print('patch-admin-316 applied ok')
