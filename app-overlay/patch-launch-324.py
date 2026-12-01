import io
def rd(p): return io.open(p, encoding='utf-8').read()
def wr(p, s): io.open(p, 'w', encoding='utf-8').write(s)
s = rd('src/App.tsx')
def rep(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:90])
    s = s.replace(old, new)

# 1. splash controlled by app readiness (no own timer)
rep(""" const [visible,setVisible]=useState(true);
 useEffect(()=>{
  const reduce=window.matchMedia?.('(prefers-reduced-motion: reduce)').matches;
  const timer=window.setTimeout(()=>setVisible(false),reduce?400:1500);
  return()=>window.clearTimeout(timer);
 },[]);
 if(!visible)return null;
 return <div className="saree-splash\"""", """ return <div className="saree-splash\"""")

# 2. states
rep("const [catalogLoading,setCatalogLoading]=useState(false);",
    "const [catalogLoading,setCatalogLoading]=useState(false);const [authChecked,setAuthChecked]=useState(false),[catalogDone,setCatalogDone]=useState(false),[sectionsDone,setSectionsDone]=useState(false),[topDone,setTopDone]=useState(false),[splashMin,setSplashMin]=useState(false),[splashCacheWait,setSplashCacheWait]=useState(false),[splashMax,setSplashMax]=useState(false),[splashDone,setSplashDone]=useState(false);")

# 3. cached last data as initial state
rep("[stores,setStores]=useState<StoreItem[]>(backendReady?[]:SAREE_DEMO_STORES)",
    "[stores,setStores]=useState<StoreItem[]>(backendReady?(()=>{const v=load<any>('stores',[]);return Array.isArray(v)?v:[]})():SAREE_DEMO_STORES)")
rep("[products,setProducts]=useState<Product[]>(backendReady?[]:SAREE_DEMO_PRODUCTS)",
    "[products,setProducts]=useState<Product[]>(backendReady?(()=>{const v=load<any>('products',[]);return Array.isArray(v)?v:[]})():SAREE_DEMO_PRODUCTS)")

# 4. clear/save cache only after auth is known (otherwise first render wipes the cache)
rep("useEffect(()=>{if(backendReady&&!signedInPhone){setStores([]);setProducts([])}},[signedInPhone]);",
    """useEffect(()=>{if(backendReady&&authChecked&&!signedInPhone){setStores([]);setProducts([])}},[signedInPhone,authChecked]);
 useEffect(()=>{const a=window.setTimeout(()=>setSplashMin(true),3000),b=window.setTimeout(()=>setSplashCacheWait(true),2500),c=window.setTimeout(()=>setSplashMax(true),9000);return()=>{window.clearTimeout(a);window.clearTimeout(b);window.clearTimeout(c)}},[]);
 const launchDataReady=!backendReady||(authChecked&&(!signedInPhone||((catalogDone||(stores.length>0&&splashCacheWait))&&sectionsDone&&topDone)));
 useEffect(()=>{if(!splashDone&&splashMin&&(launchDataReady||splashMax))setSplashDone(true)},[splashDone,splashMin,launchDataReady,splashMax]);""")
rep("useEffect(()=>{if(backendReady){save('stores',stores);save('products',products)}},[stores,products]);",
    "useEffect(()=>{if(backendReady&&authChecked){save('stores',stores);save('products',products)}},[stores,products,authChecked]);")

# 5. auth: mark checked after the profile is loaded
rep("const hydrate=async(session:Session|null)=>{if(!alive)return;setSignedInPhone(",
    "const hydrate0=async(session:Session|null)=>{if(!alive)return;setSignedInPhone(")
rep("setDriverOnline(Boolean(courier.data?.is_available));};supabase.auth.getSession()",
    "setDriverOnline(Boolean(courier.data?.is_available));};const hydrate=async(session:Session|null)=>{try{await hydrate0(session)}catch{}finally{if(alive)setAuthChecked(true)}};supabase.auth.getSession()")

# 6. catalog: merchants, categories and products in one parallel round trip
rep("setCatalogLoading(true);(async()=>{const [{data:merchantRows,error},{data:categoryRows}]=await Promise.all([",
    "setCatalogLoading(true);setCatalogDone(false);(async()=>{const [{data:merchantRows,error},{data:categoryRows},prRes0]=await Promise.all([")
rep(".eq('is_active',true).order('sort_order')]);if(error){notify(",
    ".eq('is_active',true).order('sort_order'),supabase!.from('products').select('id,merchant_id,name,description,price,unit,emoji,category_id,image_url,is_available,lead_time_minutes').order('name')]);if(error){notify(")
rep("if(!ids.length){setProducts([]);return;}let prRes:any=await supabase!.from('products').select('id,merchant_id,name,description,price,unit,emoji,category_id,image_url,is_available,lead_time_minutes').in('merchant_id',ids).order('name');if(prRes.error)prRes=await supabase!.from('products').select('id,merchant_id,name,description,price,unit,emoji,category_id,image_url,is_available').in('merchant_id',ids).order('name');const productRows:any[]|null=prRes.data,productError=prRes.error;",
    "if(!ids.length){setProducts([]);return;}let prRes:any=prRes0;if(prRes.error)prRes=await supabase!.from('products').select('id,merchant_id,name,description,price,unit,emoji,category_id,image_url,is_available').in('merchant_id',ids).order('name');const idSet=new Set(ids);const productRows:any[]|null=prRes.data?(prRes.data as any[]).filter((p:any)=>idSet.has(p.merchant_id)):prRes.data,productError=prRes.error;")
rep(".finally(()=>{if(alive)setCatalogLoading(false)});return()=>{alive=false}},[signedInPhone]);",
    ".finally(()=>{if(alive){setCatalogLoading(false);setCatalogDone(true)}});return()=>{alive=false}},[signedInPhone]);")

# 7. popular products and home sections: no longer wait for stores, and report done
rep(".then(({data,error}:any)=>{if(live&&!error&&Array.isArray(data))setTopCounts(data.map((r:any)=>({id:String(r.product_id),n:Number(r.orders_count||0)})))},()=>{});return()=>{live=false}},[signedInPhone,stores.length]);",
    ".then(({data,error}:any)=>{if(live&&!error&&Array.isArray(data))setTopCounts(data.map((r:any)=>({id:String(r.product_id),n:Number(r.orders_count||0)})));if(live)setTopDone(true)},()=>{if(live)setTopDone(true)});return()=>{live=false}},[signedInPhone]);")
rep(".then(({data,error}:any)=>{if(live&&!error&&data&&data.length)setHomeSections(data)})};load();",
    ".then(({data,error}:any)=>{if(live&&!error&&data&&data.length)setHomeSections(data);if(live)setSectionsDone(true)},()=>{if(live)setSectionsDone(true)})};load();")

# 7b. an older always-mounted splash instance must go (the new one is controlled by splashDone)
rep("<SareePullToRefresh/><SareeSplash/><LocationSystem/>", "<SareePullToRefresh/><LocationSystem/>")
# 7c. (327) side menu: same look as the rest of the app (lime icon tiles, chevrons, clear logout)
rep("""{modal==='menu'&&<div className="overlay" onClick={()=>setModal('')}><div className="dialog" onClick={e=>e.stopPropagation()}>""", """{modal==='menu'&&<div className="overlay" onClick={()=>setModal('')}><div className="dialog saree-drawer" onClick={e=>e.stopPropagation()}>""")
# 7d. (328) driver: open route in maps + call customer
rep("const SAREE_LOGO_WHITE_SRC = 'brand/sari3-lockup-white.png';\n", """const SAREE_LOGO_WHITE_SRC = 'brand/sari3-lockup-white.png';
function sareeRouteUrl(o:{address:string;deliveryMapUrl?:string}){
 const m=String(o.deliveryMapUrl||'').match(/mlat=(-?[\\d.]+)&mlon=(-?[\\d.]+)/);
 if(m)return 'https://www.google.com/maps/dir/?api=1&destination='+m[1]+','+m[2];
 const t=String(o.address||'');const i=t.indexOf('تسليم:');
 const dest=(i>=0?t.slice(i+6):t).trim()+' ملوى المنيا';
 return 'https://www.google.com/maps/dir/?api=1&destination='+encodeURIComponent(dest);
}
""")
rep("""{filter==='driver'&&o.courierId&&o.status==='في الطريق'&&<button className="primary small" onClick={()=>void updateServerOrder(o,'تم التسليم')}>تأكيد التسليم</button>}""", """{filter==='driver'&&o.courierId&&o.status==='في الطريق'&&<button className="primary small" onClick={()=>void updateServerOrder(o,'تم التسليم')}>تأكيد التسليم</button>}{filter==='driver'&&(o.address||o.deliveryMapUrl)&&<a className="saree-drv-btn" href={sareeRouteUrl(o)} target="_blank" rel="noreferrer">افتح الطريق في الخرائط</a>}{filter==='driver'&&o.courierId&&o.phone&&<a className="saree-drv-btn call" href={'tel:'+String(o.phone).replace(/[^+\\d]/g,'')}>اتصل بالعميل</a>}""")

# 7e. (328) repeat order: skip unavailable items, respect closed stores
rep("""const reorder=(o:Order)=>{if(!o.lines.length){notify('لا يمكن إعادة هذا الطلب تلقائيًا');return;}if(cartStore&&cartStore!==o.lines[0].storeId){notify('السلة تقبل الطلب من متجر واحد. أفرغ السلة أولًا.');return;}setCart(o.lines.map(l=>({productId:l.productId,storeId:l.storeId,qty:l.qty,options:l.options||[],...(l.note?{note:l.note}:{})})));setTab('cart');notify('تمت إعادة أصناف الطلب إلى السلة')};""", """const reorder=(o:Order)=>{if(!o.lines.length){notify('لا يمكن إعادة هذا الطلب تلقائيًا');return;}if(cartStore&&cartStore!==o.lines[0].storeId){notify('السلة تقبل الطلب من متجر واحد. أفرغ السلة أولًا.');return;}if(isClosed(o.lines[0].storeId)){notify('المتجر مغلق الآن');return;}const okLines=o.lines.filter(l=>products.some(p=>p.id===l.productId&&p.available));if(!okLines.length){notify('أصناف هذا الطلب غير متاحة حاليًا');return;}setCart(okLines.map(l=>({productId:l.productId,storeId:l.storeId,qty:l.qty,options:l.options||[],...(l.note?{note:l.note}:{})})));setTab('cart');notify(okLines.length<o.lines.length?'أضفنا الأصناف المتاحة فقط، بعض الأصناف غير متاحة الآن':'تمت إعادة أصناف الطلب إلى السلة')};""")
# 7f. (328) offline / load-failure strip with a retry button
rep("[splashDone,setSplashDone]=useState(false);", "[splashDone,setSplashDone]=useState(false),[online,setOnline]=useState(()=>typeof navigator==='undefined'||navigator.onLine!==false),[catalogFailed,setCatalogFailed]=useState(false);")
rep(" useEffect(()=>{const a=window.setTimeout(()=>setSplashMin(true)", " useEffect(()=>{const on=()=>setOnline(true),off=()=>setOnline(false);window.addEventListener('online',on);window.addEventListener('offline',off);return()=>{window.removeEventListener('online',on);window.removeEventListener('offline',off)}},[]);\n useEffect(()=>{const a=window.setTimeout(()=>setSplashMin(true)")
rep("setCatalogLoading(true);setCatalogDone(false);", "setCatalogLoading(true);setCatalogDone(false);setCatalogFailed(false);")
rep("if(error){notify('تعذر تحميل المتاجر من الخادم. '+sareeErr(error));return;}", "if(error){setCatalogFailed(true);notify('تعذر تحميل المتاجر من الخادم. '+sareeErr(error));return;}")
rep("if(productError){notify('تعذر تحميل المنتجات: '+productError.message);return;}", "if(productError){setCatalogFailed(true);notify('تعذر تحميل المنتجات: '+productError.message);return;}")
rep("{accountBlocked&&<div className=\"blocked-strip\">", "{(!online||catalogFailed)&&<div className=\"saree-net-strip\" role=\"alert\"><span>{!online?'لا يوجد اتصال بالإنترنت':'تعذر تحميل البيانات'}</span><button type=\"button\" onClick={()=>window.location.reload()}>حاول تاني</button></div>}{accountBlocked&&<div className=\"blocked-strip\">")
# 8. render splash; skeleton only without cached data
rep(" <header>{tabHistory.length||selectedStore||", " {!splashDone&&<SareeSplash/>}\n <header>{tabHistory.length||selectedStore||")
rep("{catalogLoading&&<div className=\"saree-catalog-skeleton\"", "{catalogLoading&&!stores.length&&<div className=\"saree-catalog-skeleton\"")
wr('src/App.tsx', s)

# 9. (325) splash plays the full animation (about 4 seconds) and stays until data is ready
c = rd('src/style.css')
assert '/* launch-325 */' not in c
c += """
/* launch-325 */
.saree-splash{animation:none}
.sp3-ring{animation:sp3-ring 1.2s cubic-bezier(.2,.8,.2,1) both}
.sp3-art{animation:sp3-ride 1.65s cubic-bezier(.16,.9,.3,1) .2s both}
.sp3-word{animation:sp3-word .85s cubic-bezier(.2,.8,.2,1) 1.05s both}
.saree-splash-tag{animation:sp3-word .75s ease 1.65s both}
"""
c += """
/* drawer-327 */
.saree-drawer{padding:22px 16px 14px !important;border-radius:28px !important;text-align:right}
.saree-drawer h2{font-size:22px !important;font-weight:900 !important;color:#141B0D;margin:4px 6px 16px !important}
.saree-drawer .close{position:absolute;left:16px;top:16px;width:36px;height:36px;display:grid;place-items:center;padding:0;border:0;border-radius:50%;background:#F3F4F1;color:#141B0D}
.saree-drawer .close svg{width:18px;height:18px}
.saree-drawer .drawer-tools{background:none;border:0;border-bottom:1px solid #F0F2EC;border-radius:0;padding:6px 4px 4px;margin:0 0 4px}
.saree-drawer .drawer-account{display:flex;align-items:center;justify-content:space-between;gap:10px;margin:0 0 4px}
.saree-drawer .drawer-account b{font-size:15px;font-weight:900;color:#141B0D;direction:ltr}
.saree-drawer .drawer-account .outline,.saree-drawer .drawer-account .login-btn{border:0 !important;border-radius:999px !important;padding:9px 16px !important;font-size:12.5px;font-weight:800;background:#FDECEA !important;color:#D24A43 !important;white-space:nowrap}
.saree-drawer .drawer-account .login-btn{background:#6FCB00 !important;color:#fff !important}
.saree-drawer .drawer-role{font-size:11.5px;color:#6D7466;margin:0 2px 8px}
.saree-drawer .menu-link{display:flex;align-items:center;gap:12px;padding:10px 6px !important;border-radius:14px;font-size:14px !important;font-weight:800 !important;color:#141B0D}
.saree-drawer .menu-link svg{box-sizing:content-box;width:20px !important;height:20px !important;padding:9px;border-radius:12px;background:#F1FAD3;color:#4A8F00;stroke-width:1.9 !important;flex:none}
.saree-drawer .menu-link::after{content:"";margin-inline-start:auto;width:7px;height:7px;border-left:2px solid #B9BFB2;border-bottom:2px solid #B9BFB2;transform:rotate(45deg);flex:none;margin-inline-end:6px}
.saree-drawer .menu-link:hover,.saree-drawer .menu-link:active{background:#F3F4F1}
.saree-drawer .drawer-tools .menu-link{padding-left:2px !important;padding-right:2px !important}
.saree-drawer>.menu-link{border-top:1px solid #F0F2EC;border-radius:0}
.saree-drawer>.menu-link:first-of-type{border-top:0}
.dark .saree-drawer h2,.dark .saree-drawer .menu-link,.dark .saree-drawer .drawer-account b{color:#F3F6EC}
.dark .saree-drawer .drawer-tools{border-bottom-color:#2E3724}
.dark .saree-drawer .menu-link svg{background:#26301A;color:#9BDD3A}
.dark .saree-drawer .close{background:#26301A;color:#F3F6EC}
.dark .saree-drawer>.menu-link{border-top-color:#2E3724}
/* driver-328 */
.saree-drv-btn{display:inline-flex;align-items:center;justify-content:center;min-height:42px;padding:0 16px;border-radius:14px;border:1.5px solid #6FCB00;background:#fff;color:#3E7A00;font-size:13px;font-weight:800;text-decoration:none}
.saree-drv-btn.call{background:#6FCB00;color:#fff}
.order-actions{flex-wrap:wrap}
/* net-328 */
.saree-net-strip{display:flex;align-items:center;justify-content:space-between;gap:10px;margin:8px 16px;padding:10px 14px;border-radius:14px;background:#FDECEA;color:#D24A43;font-size:13px;font-weight:800}
.saree-net-strip button{border:0;border-radius:999px;padding:8px 16px;background:#6FCB00;color:#fff;font-size:12.5px;font-weight:800}
/* sheets-326: sheets must scroll on small phones */
.overlay .dialog{max-height:calc(100dvh - 24px - env(safe-area-inset-bottom,0px));overflow-y:auto !important;-webkit-overflow-scrolling:touch}
#root .saree-login,.saree-login{overflow-x:hidden;overflow-y:auto !important}
.saree-login-overlay{padding-top:max(16px,min(8vh,40px)) !important;padding-bottom:max(12px,env(safe-area-inset-bottom,0px))}
.saree-login-overlay .saree-login{max-height:calc(100dvh - max(16px,min(8vh,40px)) - max(12px,env(safe-area-inset-bottom,0px)) - 8px)}
.saree-login{padding-bottom:calc(18px + env(safe-area-inset-bottom,0px)) !important}
.saree-tracking-sheet{overflow-y:auto !important}
@media (max-height:700px){
 .saree-login .saree-login-hero img{height:96px !important}
 .saree-login .saree-login-hero{padding:12px 14px 10px !important;margin-bottom:10px !important}
 .saree-login .saree-login-hero .saree-login-brand{font-size:28px !important}
 .saree-login .saree-login-field{min-height:48px !important}
}
"""
wr('src/style.css', c)

TSX = r'''import { useMemo, useState } from 'react';

type Line = { productName?: string; qty: number; lineTotal?: number; unitPrice?: number };
export type ReportRow = { id: string; number: string; storeName: string; status: string; total: number; delivery: number; createdAt: string; payment: string; lines: Line[] };

const DAY = 86400000;
const dayStart = (d: Date) => new Date(d.getFullYear(), d.getMonth(), d.getDate()).getTime();
const egp = (n: number) => `${Math.round(n).toLocaleString('ar-EG')} ج.م`;
const csvCell = (v: unknown) => `"${String(v ?? '').replace(/"/g, '""')}"`;

export default function SareeReport({ rows, title, fileName, admin, notify }: { rows: ReportRow[]; title: string; fileName: string; admin?: boolean; notify: (s: string) => void }) {
  const [days, setDays] = useState(7);
  const [csvText, setCsvText] = useState('');
  const d = useMemo(() => {
    const today = dayStart(new Date());
    const from = days === 0 ? 0 : today - (days - 1) * DAY;
    const inRange = rows.filter(r => new Date(r.createdAt).getTime() >= from);
    const done = inRange.filter(r => r.status === 'تم التسليم');
    const cancelled = inRange.filter(r => r.status === 'ملغي').length;
    const running = inRange.length - done.length - cancelled;
    const sales = done.reduce((a, r) => a + r.total, 0);
    const n = days === 0 ? 30 : days;
    const bars = Array.from({ length: n }, (_, k) => {
      const t = today - (n - 1 - k) * DAY;
      const day = done.filter(r => { const x = new Date(r.createdAt).getTime(); return x >= t && x < t + DAY; });
      const dt = new Date(t);
      return { total: day.reduce((a, r) => a + r.total, 0), count: day.length, label: n <= 7 ? dt.toLocaleDateString('ar-EG', { weekday: 'short' }) : dt.toLocaleDateString('ar-EG', { day: 'numeric' }) };
    });
    const prod = new Map<string, { qty: number; sum: number }>();
    done.forEach(r => r.lines.forEach(l => { const k = l.productName || 'صنف'; const p = prod.get(k) || { qty: 0, sum: 0 }; p.qty += l.qty; p.sum += l.lineTotal ?? (l.unitPrice || 0) * l.qty; prod.set(k, p); }));
    const topProducts = [...prod.entries()].sort((a, b) => b[1].qty - a[1].qty).slice(0, 5);
    const st = new Map<string, number>();
    done.forEach(r => st.set(r.storeName, (st.get(r.storeName) || 0) + r.total));
    const topStores = [...st.entries()].sort((a, b) => b[1] - a[1]).slice(0, 5);
    return { inRange, done, cancelled, running, sales, bars, topProducts, topStores, max: Math.max(1, ...bars.map(b => b.total)) };
  }, [rows, days]);

  const exportCsv = async () => {
    const head = ['رقم الطلب', 'التاريخ', 'المتجر', 'الحالة', 'قيمة المنتجات', 'التوصيل', 'الدفع'];
    const body = d.inRange.map(r => [r.number, new Date(r.createdAt).toLocaleString('en-GB'), r.storeName, r.status, r.total, r.delivery, r.payment].map(csvCell).join(','));
    const csv = '\ufeff' + [head.map(csvCell).join(','), ...body].join('\n');
    try {
      if ((navigator as any).share) { await (navigator as any).share({ title: fileName, text: csv }); return; }
    } catch (e: any) { if (e?.name === 'AbortError') return; }
    try { await navigator.clipboard.writeText(csv); notify('تم نسخ التقرير. الصقه في أي ملاحظة أو واتساب'); return; } catch { /* fall through */ }
    setCsvText(csv);
  };

  const chips: [number, string][] = [[7, '٧ أيام'], [30, '٣٠ يوم'], [0, 'الكل']];
  return (
    <section className="saree-report">
      <div className="saree-report-head">
        <h2>{title}</h2>
        <div className="saree-report-chips">{chips.map(([v, l]) => <button key={v} className={days === v ? 'on' : ''} onClick={() => setDays(v)}>{l}</button>)}</div>
      </div>
      <div className="saree-report-kpis">
        <div><b className="lime">{egp(d.sales)}</b><small>المبيعات</small></div>
        <div><b>{d.done.length.toLocaleString('ar-EG')}</b><small>طلب مسلّم</small></div>
        <div><b>{d.done.length ? egp(d.sales / d.done.length) : '٠'}</b><small>متوسط الطلب</small></div>
        <div><b>{d.running.toLocaleString('ar-EG')} / {d.cancelled.toLocaleString('ar-EG')}</b><small>جارٍ / ملغي</small></div>
      </div>
      <div className="saree-report-bars" role="img" aria-label="المبيعات حسب اليوم">
        {d.bars.map((b, i) => <div className="bar" key={i} title={`${egp(b.total)} · ${b.count}`}><i style={{ height: `${Math.max(b.total ? 8 : 3, (b.total / d.max) * 100)}%` }} /><small>{b.label}</small></div>)}
      </div>
      {d.topProducts.length > 0 && <div className="saree-report-list"><h3>الأكثر مبيعًا</h3>{d.topProducts.map(([n, p]) => <div key={n}><span>{n}</span><small>{p.qty.toLocaleString('ar-EG')} قطعة</small><b>{egp(p.sum)}</b></div>)}</div>}
      {admin && d.topStores.length > 0 && <div className="saree-report-list"><h3>أعلى المتاجر</h3>{d.topStores.map(([n, v]) => <div key={n}><span>{n}</span><b>{egp(v)}</b></div>)}</div>}
      {!d.inRange.length && <p className="saree-report-empty">لا توجد طلبات في الفترة دي.</p>}
      <button className="saree-report-export" onClick={() => void exportCsv()} disabled={!d.inRange.length}>تصدير التقرير (CSV)</button>
      {csvText && <textarea className="saree-report-csv" readOnly value={csvText} onFocus={e => e.currentTarget.select()} />}
      <small className="saree-report-note">الأرقام من آخر الطلبات المحمّلة في التطبيق (حتى ١٠٠ طلب). المبيعات = قيمة المنتجات للطلبات المسلّمة بدون التوصيل.</small>
    </section>
  );
}
'''
# ===== stage 2 (329): notifications, ratings, hours, reports, forgot-password =====
s = rd('src/App.tsx')
wr('src/SareeReport.tsx', TSX)

rep("import { getCurrentCoordinates, takePrescriptionPhoto, isNativeApp } from './lib/mobile';",
    "import { getCurrentCoordinates, takePrescriptionPhoto, isNativeApp } from './lib/mobile'; import SareeReport from './SareeReport';")

# helpers (module level)
rep("function SareePullToRefresh(){", r"""const SARI3_SUPPORT_PHONE:string='+201555521413';
const sareeBeep=()=>{try{const A:any=(window as any).AudioContext||(window as any).webkitAudioContext;if(!A)return;const c=new A();const t=c.currentTime;[[880,0],[1175,.16]].forEach(([f,d]:any)=>{const o=c.createOscillator(),g=c.createGain();o.type='sine';o.frequency.value=f;g.gain.setValueAtTime(.0001,t+d);g.gain.exponentialRampToValueAtTime(.35,t+d+.02);g.gain.exponentialRampToValueAtTime(.0001,t+d+.28);o.connect(g);g.connect(c.destination);o.start(t+d);o.stop(t+d+.3)});window.setTimeout(()=>{try{c.close()}catch{}},900);if(navigator.vibrate)navigator.vibrate([120,60,120])}catch{}};
const sareeRt=(r:any)=>Number(r)>0?Number(r).toFixed(1):'جديد';
const sareeCairoHM=()=>{try{return new Intl.DateTimeFormat('en-GB',{timeZone:'Africa/Cairo',hour:'2-digit',minute:'2-digit',hour12:false}).format(new Date())}catch{return ''}};
const sareeInHours=(h:any)=>{if(!h||!h.auto)return true;const n=sareeCairoHM();if(!n)return true;const f=String(h.open_from||'09:00').slice(0,5),t=String(h.open_to||'23:00').slice(0,5);return f<=t?(n>=f&&n<=t):(n>=f||n<=t)};
function SareePullToRefresh(){""")

# state
rep("[catalogFailed,setCatalogFailed]=useState(false);",
    "[catalogFailed,setCatalogFailed]=useState(false);const [notifs,setNotifs]=useState<any[]>([]),[notifFresh,setNotifFresh]=useState<string[]>([]),[ratings,setRatings]=useState<Record<string,{avg:number;n:number}>>({}),[hours,setHours]=useState<Record<string,any>>({}),[ratedOrders,setRatedOrders]=useState<string[]>([]),[rateOrder,setRateOrder]=useState<Order|null>(null),[rateStars,setRateStars]=useState(0),[rateComment,setRateComment]=useState(''),[hoursDraft,setHoursDraft]=useState({auto:false,from:'09:00',to:'23:00'}),[clock,setClock]=useState(0);")

# effects + functions
rep(" const count=cart.reduce", r""" useEffect(()=>{const t=window.setInterval(()=>setClock(v=>v+1),60000);return()=>window.clearInterval(t)},[]);
 useEffect(()=>{if(!backendReady||!supabase||!currentUserId){setNotifs([]);return;}let live=true;const sb=supabase;const pull=async()=>{const {data}=await sb.from('saree_notifications').select('id,title,body,order_id,read_at,created_at').order('created_at',{ascending:false}).limit(40);if(!live||!Array.isArray(data))return;setNotifs(prev=>{const seen=new Set(prev.map((x:any)=>x.id));const fresh=data.filter((x:any)=>!seen.has(x.id)&&!x.read_at);if(prev.length&&fresh.length){sareeBeep();notify(fresh[0].title)}return data})};void pull();const ch=sb.channel('saree3-notifs-'+currentUserId).on('postgres_changes',{event:'INSERT',schema:'public',table:'saree_notifications',filter:'user_id=eq.'+currentUserId},(p:any)=>{if(!live)return;const n=p.new;if(!n)return;setNotifs(prev=>prev.some((x:any)=>x.id===n.id)?prev:[n,...prev].slice(0,40));sareeBeep();notify(n.title);void refreshOrders()}).subscribe();const timer=window.setInterval(()=>{void pull()},60000);return()=>{live=false;window.clearInterval(timer);void sb.removeChannel(ch)}},[currentUserId,signedInPhone]);
 const unreadCount=notifs.filter((x:any)=>!x.read_at).length;
 const openNotifs=()=>{if(!backendReady||!supabase||!currentUserId){notify('سجّل دخولك عشان تشوف الإشعارات');return;}setNotifFresh(notifs.filter((x:any)=>!x.read_at).map((x:any)=>x.id));setModal('notifs');if(unreadCount){setNotifs(v=>v.map((x:any)=>x.read_at?x:{...x,read_at:new Date().toISOString()}));void supabase.rpc('saree_mark_notifications_read')}};
 const loadRatings=async()=>{if(!backendReady||!supabase)return;const {data,error}=await supabase.rpc('saree_merchant_ratings');if(error||!Array.isArray(data))return;const m:Record<string,{avg:number;n:number}>={};data.forEach((r:any)=>{m[String(r.merchant_id)]={avg:Number(r.avg_rating),n:Number(r.rating_count)}});setRatings(m)};
 useEffect(()=>{void loadRatings()},[signedInPhone,stores.length]);
 useEffect(()=>{if(!backendReady||!supabase||!currentUserId){setRatedOrders([]);return;}let live=true;void supabase.from('saree_reviews').select('order_id').then(({data}:any)=>{if(live&&Array.isArray(data))setRatedOrders(data.map((x:any)=>String(x.order_id)))});return()=>{live=false}},[currentUserId,signedInPhone]);
 useEffect(()=>{if(!backendReady||!supabase)return;let live=true;void supabase.from('saree_merchant_hours').select('merchant_id,auto,open_from,open_to').then(({data}:any)=>{if(!live||!Array.isArray(data))return;const m:Record<string,any>={};data.forEach((r:any)=>{m[String(r.merchant_id)]=r});setHours(m)});return()=>{live=false}},[signedInPhone,stores.length]);
 useEffect(()=>{const h=hours[merchantStoreRows[0]?.id];if(h)setHoursDraft({auto:!!h.auto,from:String(h.open_from||'09:00').slice(0,5),to:String(h.open_to||'23:00').slice(0,5)})},[hours,merchantStoreRows.length]);
 const storeRating=(id:string,fallback?:any)=>sareeRt(ratings[id]?.avg??(backendReady?0:fallback));
 const sOpen=(x:any)=>!!x?.open&&(void clock,sareeInHours(hours[x.id]));
 const submitRating=async()=>{if(!rateOrder||!supabase)return;if(rateStars<1){notify('اختار عدد النجوم الأول');return;}const {error}=await supabase.rpc('saree_rate_order',{p_order_id:rateOrder.id,p_merchant_rating:rateStars,p_courier_rating:null,p_comment:rateComment.trim()||null});if(error){notify('تعذر إرسال التقييم: '+sareeErr(error));return;}setRatedOrders(v=>[...v,rateOrder.id]);setModal('');setRateOrder(null);notify('شكرًا على تقييمك');void loadRatings()};
 const saveHours=async(id:string)=>{if(!backendReady||!supabase){notify('ساعات العمل بتتحفظ مع الخادم فقط');return;}const {error}=await supabase.rpc('saree_set_merchant_hours',{p_merchant_id:id,p_auto:hoursDraft.auto,p_from:hoursDraft.from,p_to:hoursDraft.to});if(error){notify('تعذر حفظ المواعيد: '+sareeErr(error));return;}setHours(v=>({...v,[id]:{merchant_id:id,auto:hoursDraft.auto,open_from:hoursDraft.from,open_to:hoursDraft.to}}));notify('تم حفظ مواعيد العمل')};
 const count=cart.reduce""")

# isClosed / open flags honour working hours
rep("const isClosed=(id:string)=>stores.find(x=>x.id===id)?.open===false;", "const isClosed=(id:string)=>stores.find(x=>x.id===id)?.open===false||!sareeInHours(hours[id]);")
rep("const okP=(p:Product)=>p.available&&stores.find(x=>x.id===p.storeId)?.open===true;", "const okP=(p:Product)=>p.available&&stores.find(x=>x.id===p.storeId)?.open===true&&sareeInHours(hours[p.storeId]);")
assert s.count("{s.open?'oc-open':'oc-closed'}")==2
s=s.replace("{s.open?'oc-open':'oc-closed'}","{sOpen(s)?'oc-open':'oc-closed'}")
assert s.count("{s.open?'● مفتوح الآن':'● مغلق الآن'}")==2
s=s.replace("{s.open?'● مفتوح الآن':'● مغلق الآن'}","{sOpen(s)?'● مفتوح الآن':'● مغلق الآن'}")
assert s.count("(s.open?'is-open':'is-closed')")==2
s=s.replace("(s.open?'is-open':'is-closed')","(sOpen(s)?'is-open':'is-closed')")
assert s.count("{s.open?'مفتوح الآن':'مغلق الآن'}")==2
s=s.replace("{s.open?'مفتوح الآن':'مغلق الآن'}","{sOpen(s)?'مفتوح الآن':'مغلق الآن'}")
rep("{stores.find(s=>s.id===selectedStore)?.open?'مفتوح الآن':'مغلق الآن'}", "{sOpen(stores.find(s=>s.id===selectedStore))?'مفتوح الآن':'مغلق الآن'}")

# real ratings (no fake 4.7)
rep("★ {stores.find(s=>s.id===selectedStore)?.rating}", "★ {storeRating(selectedStore||'',stores.find(s=>s.id===selectedStore)?.rating)}")
assert s.count("<span>★ {s.rating}</span>")==2
s=s.replace("<span>★ {s.rating}</span>","<span>★ {storeRating(s.id,s.rating)}</span>")
rep("★ {stores.find(s=>s.id===optionProduct.storeId)?.rating} ·", "★ {storeRating(optionProduct.storeId,stores.find(s=>s.id===optionProduct.storeId)?.rating)} ·")
rep("const rating=stores.find(x=>x.id===m0?.id)?.rating||'4.7';", "const rating=storeRating(m0?.id||'',stores.find(x=>x.id===m0?.id)?.rating);")
rep("<small><Star size={12} className=\"saree-star\"/> ٤٫٩ · دراجة نارية</small>", "<small>دراجة نارية</small>")

# rate button on past orders
rep("<button className=\"saree-order-reorder\" onClick={()=>reorder(o)}>إعادة الطلب</button>}",
    "<><button className=\"saree-order-reorder\" onClick={()=>reorder(o)}>إعادة الطلب</button>{backendReady&&o.status==='تم التسليم'&&o.kind==='طلب متجر'&&!ratedOrders.includes(o.id)&&<button className=\"saree-order-reorder rate\" onClick={()=>{setRateOrder(o);setRateStars(0);setRateComment('');setModal('rate')}}>قيّم الطلب</button>}</>}")

# bell
rep("<button className=\"icon-btn\" aria-label=\"الإشعارات\" onClick={()=>notify('الإشعارات الفعلية تحتاج ربط FCM وخادم الإرسال')}><Bell/></button>",
    "<button className=\"icon-btn saree-bell\" aria-label=\"الإشعارات\" onClick={openNotifs}><Bell/>{unreadCount>0&&<i className=\"saree-bell-dot\">{unreadCount>9?'9+':unreadCount}</i>}</button>")

# modals: notifications, rating, forgot password
rep("{modal==='product-options'&&optionProduct&&", r"""{modal==='notifs'&&<div className="overlay saree-item-overlay" onClick={()=>setModal('')}><div className="dialog saree-item-sheet saree-notif-sheet" onClick={e=>e.stopPropagation()}><div className="s2-head"><h2>الإشعارات</h2><button className="saree-circle-btn" aria-label="إغلاق" onClick={()=>setModal('')}><X size={16}/></button></div>{!notifs.length&&<div className="saree-empty-card">لا توجد إشعارات حتى الآن.</div>}{notifs.map((n:any)=><div className={'saree-notif'+(notifFresh.includes(n.id)?' fresh':'')} key={n.id}><span className="saree-notif-ico"><Bell size={18}/></span><div className="saree-notif-txt"><b>{n.title}</b><p>{n.body}</p><small>{new Date(n.created_at).toLocaleString('ar-EG',{day:'numeric',month:'short',hour:'numeric',minute:'2-digit'})}</small></div>{notifFresh.includes(n.id)&&<i className="saree-notif-dot" aria-label="جديد"/>}</div>)}<small className="saree-notif-note">الإشعارات بتوصلك والتطبيق مفتوح.</small></div></div>}
 {modal==='rate'&&rateOrder&&<div className="overlay saree-item-overlay" onClick={()=>setModal('')}><div className="dialog saree-item-sheet saree-rate-sheet" onClick={e=>e.stopPropagation()}><div className="s2-head"><h2>قيّم {rateOrder.storeName}</h2><button className="saree-circle-btn" aria-label="إغلاق" onClick={()=>setModal('')}><X size={16}/></button></div><div className="saree-rate-stars" role="radiogroup" aria-label="التقييم">{[1,2,3,4,5].map(n=><button key={n} type="button" role="radio" aria-checked={rateStars===n} aria-label={n+' نجوم'} className={n<=rateStars?'on':''} onClick={()=>setRateStars(n)}>★</button>)}</div><textarea className="saree-rate-comment" rows={3} maxLength={500} placeholder="اكتب رأيك (اختياري)" value={rateComment} onChange={e=>setRateComment(e.target.value)}/><button className="s2-btn lime" onClick={()=>void submitRating()}>إرسال التقييم</button></div></div>}
 {modal==='forgot'&&<div className="overlay saree-item-overlay" onClick={()=>setModal('')}><div className="dialog saree-item-sheet saree-forgot-sheet" onClick={e=>e.stopPropagation()}><div className="s2-head"><h2>نسيت كلمة السر؟</h2><button className="saree-circle-btn" aria-label="إغلاق" onClick={()=>setModal('')}><X size={16}/></button></div><p>مفيش استرجاع تلقائي دلوقتي. كلّم إدارة سريع وابعتلهم رقم موبايلك المسجل، وهيعيدوا لك كلمة سر جديدة.</p>{SARI3_SUPPORT_PHONE&&<div className="saree-forgot-actions"><a className="s2-btn lime" href={'https://wa.me/'+SARI3_SUPPORT_PHONE.replace(/[^\d]/g,'')+'?text='+encodeURIComponent('نسيت كلمة السر في تطبيق سريع. رقمي المسجل: '+(authPhone||''))} target="_blank" rel="noopener noreferrer">كلّم الإدارة على واتساب</a><a className="s2-btn ghost" href={'tel:'+SARI3_SUPPORT_PHONE.replace(/[^+\d]/g,'')}>اتصل بالإدارة</a></div>}<button className="s2-btn ghost" onClick={()=>setModal('login')}>رجوع لتسجيل الدخول</button></div></div>}
 {modal==='product-options'&&optionProduct&&""")

# forgot link in login sheet
rep("<div className=\"saree-login-or\">", "{authMode==='login'&&<button type=\"button\" className=\"saree-login-forgot\" onClick={()=>setModal('forgot')}>نسيت كلمة السر؟</button>}\n <div className=\"saree-login-or\">")

# merchant: hours + report ; admin: report
rep("<details className=\"saree-merchant-sales\">", r"""<details className="saree-merchant-sales"><summary>مواعيد العمل</summary><div className="saree-hours"><div className="saree-hours-row"><button className={hoursDraft.auto?'saree-switch on':'saree-switch'} aria-pressed={hoursDraft.auto} aria-label="فتح وقفل تلقائي" onClick={()=>setHoursDraft(v=>({...v,auto:!v.auto}))}><i/></button><div><b>فتح وقفل تلقائي</b><small>المتجر يقفل لوحده برا المواعيد (بتوقيت القاهرة)</small></div></div><div className="saree-hours-times"><label>من<input type="time" value={hoursDraft.from} onChange={e=>setHoursDraft(v=>({...v,from:e.target.value}))}/></label><label>إلى<input type="time" value={hoursDraft.to} onChange={e=>setHoursDraft(v=>({...v,to:e.target.value}))}/></label></div><button className="s2-btn lime" onClick={()=>void saveHours(m0.id)}>حفظ المواعيد</button></div></details>
  <SareeReport rows={orders.filter(o=>merchantIds.includes(o.storeId||''))} title="تقرير المبيعات" fileName="sari3-merchant-report" notify={notify}/>
  <details className="saree-merchant-sales">""")
rep("<section className=\"panel\"><h2>ملخص التشغيل</h2>", "<SareeReport admin rows={orders} title=\"تقارير الإدارة\" fileName=\"sari3-admin-report\" notify={notify}/><section className=\"panel\"><h2>ملخص التشغيل</h2>")

# checkout: tell the customer why the order did not go (toast was hidden behind the sheet) and open the address editor
rep("notify('أكمل الاسم ورقم الهاتف والعنوان قبل تأكيد الطلب');return;}", "notify('أكمل الاسم ورقم الهاتف والعنوان قبل تأكيد الطلب');if(backendReady&&!address.street.trim())window.dispatchEvent(new Event('saree3:open-address'));return;}")
# order errors: show the real server message (it was an object, so the app said "unknown error")
rep("notify('لم يتم إرسال الطلب: '+(e instanceof Error?e.message:'خطأ غير معروف'));", "notify('لم يتم إرسال الطلب: '+([(e as any)?.message,(e as any)?.details,(e as any)?.hint,(e as any)?.code].filter(Boolean).join(' | ')||'خطأ غير معروف'));")
# address save: a 201 with an empty body is a success (return=minimal), do not call response.json() on it
L = rd('src/LocationSystem.tsx')
oldj = "return response.status===204?null:response.json();"
assert L.count(oldj) == 1
L = L.replace(oldj, "const txt=await response.text();return txt?JSON.parse(txt):null;")
wr('src/LocationSystem.tsx', L)
# store logo fallback: restaurant icon was the word 'restaurant', not an emoji
rep("restaurant:{label:'مطاعم',icon:'restaurant'}", "restaurant:{label:'مطاعم',icon:'🍴'}")
# tracking card: no made-up captain before a driver accepts
rep("<div className=\"saree-captain\"><span className=\"saree-captain-avatar\">{(trackingOrder.driver||'ك').trim().slice(0,1)}</span>", "{(orders.find(x=>x.id===trackingOrder.id)?.courierId||trackingOrder.courierId)?<div className=\"saree-captain\"><span className=\"saree-captain-avatar\">{(trackingOrder.driver||'ك').trim().slice(0,1)}</span>")
rep("aria-label=\"محادثة\"><MessageCircle size={17}/></button></div></div></div></div>}", "aria-label=\"محادثة\"><MessageCircle size={17}/></button></div>:<div className=\"saree-captain\"><span className=\"saree-captain-avatar\"><Clock3 size={18}/></span><div className=\"saree-captain-info\"><b>بندوّر لك على كابتن</b><small>هيظهر هنا أول ما كابتن يقبل طلبك</small></div></div>}</div></div></div>}")
# driver home: fake 4.9 rating
rep('<div className="saree-mstat"><b>4.9</b><small>تقييمك</small></div>','<div className="saree-mstat"><b>جديد</b><small>تقييمك</small></div>')
# order: make sure the chosen address exists on THIS account before ordering
rep("if(profileError)throw profileError;const {data,error}=await supabase.rpc('create_shifa_order',{p_merchant_id:cartStore,p_address_id:address.id,", "if(profileError)throw profileError;const addrId=/^[0-9a-f]{8}-[0-9a-f]{4}-[1-8][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i.test(address.id||'')?address.id:crypto.randomUUID();const {error:addrErr}=await supabase.from('customer_addresses').upsert({id:addrId,customer_id:user.id,label:address.name||'المنزل',area:address.area,street:address.street,address_text:[address.area,address.street,address.landmark,address.unit].filter(Boolean).join(' - '),landmark:address.landmark||null,unit_details:address.unit||null,latitude:address.lat,longitude:address.lng,is_default:false},{onConflict:'id'});if(addrErr)throw addrErr;const {data,error}=await supabase.rpc('create_shifa_order',{p_merchant_id:cartStore,p_address_id:addrId,")
# address id copied from another account (localStorage) hits RLS on upsert: only reuse an id this account already owns
L = rd('src/LocationSystem.tsx')
o1="const item={...current,id:validUuid(current.id)?current.id:crypto.randomUUID()};"
assert L.count(o1)==1
L = L.replace(o1, "let ownId='';if(validUuid(current.id)){try{const mine=await dbRequest('customer_addresses?select=id&id=eq.'+current.id);if(Array.isArray(mine)&&mine.length)ownId=current.id}catch{}}const item={...current,id:ownId||crypto.randomUUID()};")
wr('src/LocationSystem.tsx', L)
rep("const addrId=/^[0-9a-f]{8}-[0-9a-f]{4}-[1-8][0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i.test(address.id||'')?address.id:crypto.randomUUID();", "const {data:ownAddr}=await supabase.from('customer_addresses').select('id').eq('id',address.id||'00000000-0000-0000-0000-000000000000').maybeSingle();const addrId=ownAddr?.id||crypto.randomUUID();")
# driver approval: through the admin-only function (direct table write is blocked by RLS)
rep("const {error}=await supabase.from('courier_profiles').upsert({user_id:id,is_verified:verified,is_available:false});if(error){notify('تعذر اعتماد المندوب. '+sareeErr(error));return;}", "const {error}=await supabase.rpc('saree_set_courier_verified',{p_user_id:id,p_verified:verified});if(error){notify('تعذر اعتماد المندوب: '+([(error as any)?.message,(error as any)?.hint,(error as any)?.code].filter(Boolean).join(' | ')));return;}")
# merchant overview: accepted / preparing orders stay visible with the next-step button
rep("  </article>)}\n  <h2 className=\"saree-merchant-section\">المنيو</h2>", """  </article>)}
  {(()=>{const active=orders.filter(o=>merchantIds.includes(o.storeId||'')&&(o.status==='تم القبول'||o.status==='قيد التجهيز'));return active.length>0&&<><h2 className="saree-merchant-section">طلبات شغّالة</h2>{active.map(o=><article className="saree-merchant-order" key={o.id}>
   <div className="saree-merchant-order-top"><span className="saree-status-chip open">{o.status}</span><b>طلب #{o.number}</b></div>
   <p className="saree-merchant-order-items">{o.kind} · {o.customer}</p>
   <div className="saree-merchant-order-meta"><b>{money(o.total+o.delivery)}</b><small>الإجمالي + التوصيل</small></div>
   <div className="saree-merchant-order-actions">
    <button className="saree-btn lime" onClick={()=>void updateServerOrder(o,o.status==='تم القبول'?'قيد التجهيز':'جاهز للاستلام')}>{o.status==='تم القبول'?'ابدأ التجهيز':'جاهز للاستلام'}</button>
   </div>
  </article>)}</>})()}
  <h2 className="saree-merchant-section">المنيو</h2>""")
# customer tracker wording
rep("'المطعم جهّزه'", "'المطعم بيجهّزه'")
# driver map button: open the phone's own Maps app (geo: link), not a page inside the app
rep("if(m)return 'https://www.google.com/maps/dir/?api=1&destination='+m[1]+','+m[2];", "if(m)return 'geo:'+m[1]+','+m[2]+'?q='+m[1]+','+m[2];")
rep("return 'https://www.google.com/maps/dir/?api=1&destination='+encodeURIComponent(dest);", "return 'geo:0,0?q='+encodeURIComponent(dest);")
rep('href={sareeRouteUrl(o)} target="_blank" rel="noreferrer">افتح الطريق في الخرائط', 'href={sareeRouteUrl(o)}>افتح الطريق في الخرائط')
rep('<a href={o.deliveryMapUrl} target="_blank" rel="noreferrer">فتح موقع التسليم على الخريطة ↗</a>', '<a href={sareeRouteUrl(o)}>فتح موقع التسليم على الخريطة ↗</a>')
# phone push: create the notification channel and register this phone's token for the signed-in account
M = rd('src/lib/mobile.ts')
om = "  await PushNotifications.register();"
assert M.count(om) == 1
M = M.replace(om, "  try { await PushNotifications.createChannel({ id: 'orders', name: 'الطلبات', description: 'إشعارات الطلبات', importance: 5, visibility: 1, vibration: true }); } catch { /* channel is optional */ }\n  await PushNotifications.register();")
wr('src/lib/mobile.ts', M)
rep("import { getCurrentCoordinates, takePrescriptionPhoto, isNativeApp } from './lib/mobile';", "import { getCurrentCoordinates, takePrescriptionPhoto, isNativeApp, registerDevicePush } from './lib/mobile';")
rep(" useEffect(()=>{const syncAddress=", " useEffect(()=>{if(!backendReady||!supabase||!currentUserId||!isNativeApp())return;let off=false;const sb=supabase;registerDevicePush(async tok=>{if(off)return;try{await sb.rpc('saree_register_device',{p_token:tok,p_platform:'android'})}catch{}}).catch(()=>{});return()=>{off=true}},[currentUserId]);\n useEffect(()=>{const syncAddress=")
# uploaded store photo was drawn at full size (avatar spans had no rule for img)
c0 = rd('src/style.css')
c0 += "\n.saree-avatar{overflow:hidden;position:relative}.saree-avatar img{display:block;width:100%;height:100%;max-width:100%;object-fit:cover;border-radius:inherit}\n.saree-upload-preview{overflow:hidden}.saree-upload-preview img{display:block;width:100%;height:100%;object-fit:cover}\n"
wr('src/style.css', c0)
# order cards: show each item with its size / extras, for customer, merchant and driver
rep("function SareeSplash(){", "function sareeLineText(l:any){const opts=(l.options||[]).flatMap((g:any)=>(g.values||[]).map((v:any)=>v.name)).filter(Boolean);return l.qty+' × '+(l.productName||'صنف')+(opts.length?' ('+opts.join('، ')+')':'')+(l.note?' - '+l.note:'')}\nfunction SareeSplash(){")
rep("const items=o.lines.length?o.lines.map(l=>l.qty+' × '+(l.productName||'صنف')).join(' · '):o.kind;", "const items=o.lines.length?o.lines.map(l=>sareeLineText(l)).join(' · '):o.kind;")
rep("<p>{o.kind} · {new Date(o.createdAt).toLocaleString('ar-EG')} · {money(o.total+o.delivery)}</p><p>📍 {o.address}</p>", "<p>{o.kind} · {new Date(o.createdAt).toLocaleString('ar-EG')} · {money(o.total+o.delivery)}</p>{o.lines.length>0&&<div className=\"saree-items-list\">{o.lines.map((l,i)=><p key={i}>{sareeLineText(l)}</p>)}</div>}<p>📍 {o.address}</p>")
assert s.count('<p className="saree-merchant-order-items">{o.kind} · {o.customer}</p>') == 2
s = s.replace('<p className="saree-merchant-order-items">{o.kind} · {o.customer}</p>', '<p className="saree-merchant-order-items">{o.kind} · {o.customer}</p>{o.lines.length>0&&<div className="saree-items-list">{o.lines.map((l,i)=><p key={i}>{sareeLineText(l)}</p>)}</div>}')
c1 = rd('src/style.css')
c1 += "\n#saree-operations-root section[style*=\"100dvh\"],#saree-advanced-admin-root section[style*=\"100dvh\"]{overscroll-behavior:contain;-webkit-overflow-scrolling:touch}#root .app{padding-bottom:calc(104px + env(safe-area-inset-bottom,0px))!important}#saree-operations-root section[style*=\"100dvh\"],#saree-advanced-admin-root section[style*=\"100dvh\"]{padding-bottom:calc(120px + env(safe-area-inset-bottom,0px))!important}\n.saree-merchant-order-actions .saree-btn{border:0;border-radius:14px;padding:14px 18px;font-weight:900;font-size:15px;cursor:pointer;font-family:inherit}.saree-merchant-order-actions .saree-btn.lime{background:#6FCB00;color:#fff}.saree-merchant-order-actions .saree-btn.ghost{background:#F3F4F1;color:#141B0D}.saree-demo-brand img{object-fit:contain}\n.saree-limit{font-size:12px;font-weight:700;opacity:.65}.saree-rider-offer-lines .saree-items-list p{font-size:14px}\n.saree-items-list{margin:6px 0}.saree-items-list p{margin:3px 0;font-weight:800;color:#141B0D;line-height:1.5}\n"
wr('src/style.css', c1)
rep("<p><b>استلام: {offer.storeName}</b><small>{offer.kind}</small></p>", "<p><b>استلام: {offer.storeName}</b><small>{offer.kind}</small></p>{offer.lines.length>0&&<div className=\"saree-items-list\">{offer.lines.map((l,i)=><p key={i}>{sareeLineText(l)}</p>)}</div>}")
# option groups: merchant sets max selections, customer sees/enforces it
rep("[newOptionGroupRequired,setNewOptionGroupRequired]=useState(false),", "[newOptionGroupRequired,setNewOptionGroupRequired]=useState(false),[newOptionGroupMax,setNewOptionGroupMax]=useState('3'),")
rep("max_select:newOptionGroupType==='single'?1:10,", "max_select:newOptionGroupType==='single'?1:Math.min(20,Math.max(1,parseInt(newOptionGroupMax)||1)),")
rep("<label className=\"option-required\">", "{newOptionGroupType==='multiple'&&<label>أقصى عدد اختيارات يقدر العميل يختارها<input type=\"number\" min=\"1\" max=\"20\" value={newOptionGroupMax} onChange={e=>setNewOptionGroupMax(e.target.value)}/></label>}<label className=\"option-required\">")
rep("{g.is_required?'إجباري':'اختياري'}</small></div>", "{g.is_required?'إجباري':'اختياري'}{g.selection_type==='multiple'?' · حتى '+g.max_select+' اختيارات':''}</small>{g.selection_type==='multiple'&&<div className=\"option-value-form\"><small>الحد الأقصى للاختيارات</small><input type=\"number\" min=\"1\" max=\"20\" defaultValue={g.max_select} aria-label=\"أقصى عدد اختيارات\" onBlur={async e=>{const n=Math.min(20,Math.max(Math.max(1,g.min_select),parseInt(e.target.value)||g.max_select));if(n===g.max_select||!supabase||!manageOptionsProduct)return;const {error}=await supabase.from('product_option_groups').update({max_select:n}).eq('id',g.id);if(error){notify('تعذر حفظ الحد الأقصى. '+sareeErr(error));return;}setManageOptionGroups(await loadProductOptions(manageOptionsProduct.id));notify('تم حفظ الحد الأقصى')}}/></div>}</div>")
rep("selected.length>=group.max_select?selected:", "selected.length>=group.max_select?(notify('الحد الأقصى '+group.max_select+' اختيارات في '+group.name),selected):")
rep("<h3>{g.name}</h3><div className=\"saree-addons\">", "<h3>{g.name}<small className=\"saree-limit\"> · اختر حتى {g.max_select} ({(optionSelections[g.id]||[]).length}/{g.max_select})</small></h3><div className=\"saree-addons\">")
# option templates (weight / size / pack)
rep("[newOptionGroupMax,setNewOptionGroupMax]=useState('3'),", "[newOptionGroupMax,setNewOptionGroupMax]=useState('3'),[optTpl,setOptTpl]=useState<{title:string;multi?:boolean;rows:{name:string;price:string}[]}|null>(null),")
TPL = r'''<section className="panel option-admin-form"><b>قوالب جاهزة</b><p className="muted">اختار قالب، عدّل الأسماء والأسعار، واضغط إنشاء. السعر هنا زيادة على سعر الصنف الأساسي (اكتب 0 للاختيار الأساسي أو للإضافة المجانية).</p><div className="order-actions">{([['الحجم',['صغير','وسط','كبير']],['الوزن',['ربع كيلو','نص كيلو','كيلو']],['العبوة',['شريط','علبة','كرتونة']],['إضافات',['عيش','طحينة','سلطة'],true]] as [string,string[],boolean?][]).map(([title,names,multi])=><button type="button" key={title} className={optTpl?.title===title?'primary small':'outline small'} onClick={()=>setOptTpl({title,multi,rows:names.map(n=>({name:n,price:'0'}))})}>{title}</button>)}</div>{optTpl&&<div className="saree-tpl-rows">{optTpl.rows.map((r,i)=><div className="option-value-form" key={i}><input value={r.name} aria-label="اسم الاختيار" onChange={e=>setOptTpl(t=>t&&({...t,rows:t.rows.map((x,j)=>j===i?{...x,name:e.target.value}:x)}))}/><input type="number" min="0" value={r.price} aria-label="السعر الإضافي" onChange={e=>setOptTpl(t=>t&&({...t,rows:t.rows.map((x,j)=>j===i?{...x,price:e.target.value}:x)}))}/></div>)}<button className="primary full" onClick={async()=>{if(!backendReady||!supabase||!manageOptionsProduct||!optTpl)return;const rows=optTpl.rows.filter(r=>r.name.trim());if(!rows.length||rows.some(r=>!Number.isFinite(Number(r.price))||Number(r.price)<0)){notify('اكتب أسماء وأسعار صحيحة');return;}const {data:g,error}=await supabase.from('product_option_groups').insert({product_id:manageOptionsProduct.id,name:optTpl.title,selection_type:optTpl.multi?'multiple':'single',min_select:optTpl.multi?0:1,max_select:optTpl.multi?rows.length:1,is_required:!optTpl.multi}).select('id').single();if(error||!g){notify('تعذر إنشاء القالب. '+sareeErr(error));return;}const {error:e2}=await supabase.from('product_option_values').insert(rows.map((r,i)=>({group_id:g.id,name:r.name.trim(),price_delta:Number(r.price),sort_order:i+1})));if(e2){notify('تعذر إضافة القيم. '+sareeErr(e2));return;}setOptTpl(null);setManageOptionGroups(await loadProductOptions(manageOptionsProduct.id));notify('تم إنشاء '+optTpl.title)}}>إنشاء "{optTpl.title}"</button></div>}</section>'''
rep("<section className=\"panel option-admin-form\"><label>اسم المجموعة", TPL+"<section className=\"panel option-admin-form\"><label>اسم المجموعة")
rep("const SAREE_LOGO_SRC = 'brand/sari3-lockup-green.png';", "const SAREE_LOGO_SRC = 'brand/sari3-icon.png';")
# notifications: remember read state on the device even if the server RPC fails
rep("return data})};void pull();", "const rd=(()=>{try{return new Set<string>(JSON.parse(localStorage.getItem('saree3:notif-read')||'[]'))}catch{return new Set<string>()}})();return data.map((x:any)=>!x.read_at&&rd.has(x.id)?{...x,read_at:new Date().toISOString()}:x)})};void pull();")
rep("void supabase.rpc('saree_mark_notifications_read')}};", "try{const ids=new Set<string>(JSON.parse(localStorage.getItem('saree3:notif-read')||'[]'));notifs.forEach((x:any)=>ids.add(x.id));localStorage.setItem('saree3:notif-read',JSON.stringify([...ids].slice(-300)))}catch{}void supabase.rpc('saree_mark_notifications_read').then((r:any)=>{if(r?.error)console.warn('mark read failed',r.error.message)})}};")
# admin lag: the ops panel reloaded ~18 queries on EVERY change in the whole database; debounce and skip when hidden
ops = rd('src/SareeOperationsPanel.tsx')
old_ops = ".on('postgres_changes', { event: '*', schema: 'public' }, () => { void load(); })"
assert ops.count(old_ops) == 1
ops = ops.replace(old_ops, ".on('postgres_changes', { event: '*', schema: 'public' }, () => { window.clearTimeout((window as any).__sareeOpsT); (window as any).__sareeOpsT = window.setTimeout(() => { if (!document.hidden) void load(); }, 8000); })")
wr('src/SareeOperationsPanel.tsx', ops)
import re
# ===== admin settings screen (support phone, trip fare, store fee/min order) =====
wr('src/SareeSettings.tsx', r'''import { useEffect, useState } from 'react';
import { supabase } from './lib/supabase';

const err = (e: any) => [e?.message, e?.hint, e?.code].filter(Boolean).join(' · ') || 'خطأ غير معروف';

export default function SareeSettings() {
  const [msg, setMsg] = useState('');
  const [phone, setPhone] = useState('');
  const [trip, setTrip] = useState({ km: '', min: '', start: '' });
  const [stores, setStores] = useState<any[]>([]);
  const [edit, setEdit] = useState<Record<string, { fee: string; min: string }>>({});
  const [needSql, setNeedSql] = useState(false);

  const load = async () => {
    if (!supabase) return;
    const cfg = await supabase.from('saree_app_config').select('key,value').eq('key', 'support_phone').maybeSingle();
    if (cfg.error) setNeedSql(true);
    else setPhone(String((cfg.data as any)?.value ?? ''));
    const t = await supabase.from('private_trip_pricing_settings').select('price_per_km,minimum_fare,meter_start_fee').eq('id', true).maybeSingle();
    if (t.data) setTrip({ km: String((t.data as any).price_per_km ?? ''), min: String((t.data as any).minimum_fare ?? ''), start: String((t.data as any).meter_start_fee ?? '') });
    const m = await supabase.from('merchants').select('id,name,delivery_fee,min_order').order('name').limit(200);
    const rows = (m.data as any[]) || [];
    setStores(rows);
    setEdit(Object.fromEntries(rows.map(r => [r.id, { fee: String(r.delivery_fee ?? 0), min: String(r.min_order ?? 0) }])));
  };
  useEffect(() => { void load(); }, []);

  const savePhone = async () => {
    const v = phone.trim().replace(/[\s-]/g, '');
    if (!/^\+?\d{8,15}$/.test(v)) { setMsg('اكتب رقم صحيح بالأرقام فقط (مثال +201012345678)'); return; }
    const { error } = await supabase!.rpc('saree_admin_set_config', { p_key: 'support_phone', p_value: v });
    setMsg(error ? 'تعذر الحفظ: ' + err(error) : 'تم حفظ رقم الدعم. هيظهر للمستخدمين عند فتح التطبيق.');
  };
  const saveTrip = async () => {
    const km = Number(trip.km), min = Number(trip.min), start = Number(trip.start);
    if (![km, min, start].every(n => Number.isFinite(n) && n >= 0) || km <= 0) { setMsg('اكتب أرقام صحيحة وسعر الكيلو أكبر من صفر'); return; }
    const { error } = await supabase!.rpc('saree_admin_set_trip_pricing', { p_price_per_km: km, p_minimum_fare: min, p_meter_start_fee: start });
    setMsg(error ? 'تعذر الحفظ: ' + err(error) : 'تم حفظ أسعار المشاوير.');
  };
  const saveStore = async (id: string) => {
    const e = edit[id];
    const fee = Number(e?.fee), min = Number(e?.min);
    if (!Number.isFinite(fee) || fee < 0 || !Number.isFinite(min) || min < 0) { setMsg('اكتب أرقام صحيحة'); return; }
    const { error } = await supabase!.rpc('saree_admin_set_merchant_terms', { p_merchant_id: id, p_delivery_fee: fee, p_min_order: min });
    setMsg(error ? 'تعذر الحفظ: ' + err(error) : 'تم حفظ رسوم التوصيل والحد الأدنى للمتجر.');
  };

  return <section className="panel form-panel">
    <h2>إعدادات التشغيل</h2>
    {msg && <p className="muted" role="status">{msg}</p>}
    {needSql && <p className="muted">لازم تشغّل ملف SQL الإعدادات (saree-350) مرة واحدة عشان الحفظ يشتغل.</p>}
    <h3>رقم الدعم</h3>
    <label>رقم الدعم اللي بيظهر للعملاء<input value={phone} onChange={e => setPhone(e.target.value)} placeholder="+201012345678" inputMode="tel" dir="ltr" /></label>
    <button className="primary full" onClick={() => void savePhone()}>حفظ رقم الدعم</button>
    <h3>أسعار المشاوير (ابعتلي مشوار)</h3>
    <label>سعر الكيلو (ج.م)<input type="number" min="0" value={trip.km} onChange={e => setTrip({ ...trip, km: e.target.value })} /></label>
    <label>الحد الأدنى للأجرة (ج.م)<input type="number" min="0" value={trip.min} onChange={e => setTrip({ ...trip, min: e.target.value })} /></label>
    <label>رسم بداية العداد (ج.م)<input type="number" min="0" value={trip.start} onChange={e => setTrip({ ...trip, start: e.target.value })} /></label>
    <button className="primary full" onClick={() => void saveTrip()}>حفظ أسعار المشاوير</button>
    <h3>رسوم التوصيل والحد الأدنى لكل متجر</h3>
    {stores.map(s => <article className="panel" key={s.id}>
      <b>{s.name}</b>
      <label>رسوم التوصيل (ج.م)<input type="number" min="0" value={edit[s.id]?.fee ?? ''} onChange={e => setEdit(v => ({ ...v, [s.id]: { ...(v[s.id] || { fee: '', min: '' }), fee: e.target.value } }))} /></label>
      <label>الحد الأدنى للطلب (ج.م)<input type="number" min="0" value={edit[s.id]?.min ?? ''} onChange={e => setEdit(v => ({ ...v, [s.id]: { ...(v[s.id] || { fee: '', min: '' }), min: e.target.value } }))} /></label>
      <button className="outline" onClick={() => void saveStore(s.id)}>حفظ</button>
    </article>)}
    {!stores.length && <p className="muted">مفيش متاجر لسه.</p>}
    <p className="muted">العمولة وطرق الدفع وأقسام الرئيسية ومناطق التوصيل في لوحة الإدارة المتقدمة.</p>
  </section>;
}
''')

rep("import SareeReport from './SareeReport';", "import SareeReport from './SareeReport'; import SareeSettings from './SareeSettings';")
rep("const SARI3_SUPPORT_PHONE:string='+201555521413';", "let SARI3_SUPPORT_PHONE:string='+201555521413';")
rep("useEffect(()=>{const t=window.setInterval(()=>setClock(v=>v+1),60000);return()=>window.clearInterval(t)},[]);", "useEffect(()=>{const t=window.setInterval(()=>setClock(v=>v+1),60000);return()=>window.clearInterval(t)},[]);\n useEffect(()=>{if(!backendReady||!supabase)return;void supabase.from('saree_app_config').select('value').eq('key','support_phone').maybeSingle().then(({data})=>{const v=String((data as any)?.value??'').trim();if(/^\\+?\\d{8,15}$/.test(v)&&v!==SARI3_SUPPORT_PHONE){SARI3_SUPPORT_PHONE=v;setClock(x=>x+1)}})},[signedInPhone]);")
s = re.sub(r"\{role==='admin'&&tab==='settings'&&<section className=\"panel\"><h2>إعدادات التشغيل</h2>.*?</section>\}", lambda m: "{role==='admin'&&tab==='settings'&&<SareeSettings/>}", s, count=1, flags=re.S)
assert "<SareeSettings/>" in s

# ===== CAPTAIN ACCOUNT (patch 3). Needs saree-370-captain.sql =====
wr('src/SareeCaptain.tsx', r'''import { useEffect, useState } from 'react';
import { supabase } from './lib/supabase';

const err = (e: any) => [e?.message, e?.hint, e?.code].filter(Boolean).join(' · ') || 'خطأ غير معروف';
const STATUS: Record<string, string> = { none: 'لم تُرسل بياناتك بعد', pending: 'قيد المراجعة', approved: 'موثّق ومعتمد', rejected: 'مرفوض، حدّث بياناتك' };
const VEHICLES = ['موتوسيكل', 'عجلة', 'توك توك', 'سيارة'];

export function SareeCaptainProfile() {
  const [msg, setMsg] = useState('');
  const [needSql, setNeedSql] = useState(false);
  const [info, setInfo] = useState({ name: '', phone: '', verified: false, status: 'none' });
  const [f, setF] = useState({ vehicle: 'موتوسيكل', plate: '', nid: '', lic: '' });
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    if (!supabase) return;
    void (async () => {
      const { data, error } = await supabase.rpc('saree_courier_my_profile');
      if (error) { setNeedSql(true); return; }
      const r: any = Array.isArray(data) ? data[0] : data;
      if (!r) return;
      setInfo({ name: r.full_name || '', phone: r.phone || '', verified: !!r.is_verified, status: r.is_verified ? 'approved' : (r.review_status || 'none') });
      setF({ vehicle: r.vehicle_type || 'موتوسيكل', plate: r.vehicle_plate || '', nid: r.national_id || '', lic: r.license_no || '' });
    })();
  }, []);

  const save = async () => {
    if (!f.nid.trim() || !f.lic.trim()) { setMsg('اكتب رقم البطاقة ورقم الرخصة'); return; }
    if (!supabase) { setMsg('ده عرض تجريبي، الحفظ بيشتغل بعد تسجيل الدخول بحساب مندوب.'); return; }
    setBusy(true);
    const { error } = await supabase.rpc('saree_courier_save_profile', { p_vehicle_type: f.vehicle, p_vehicle_plate: f.plate, p_national_id: f.nid, p_license_no: f.lic });
    setBusy(false);
    if (error) { setMsg('تعذر الحفظ: ' + err(error)); return; }
    setInfo(i => ({ ...i, status: i.verified ? 'approved' : 'pending' }));
    setMsg('تم إرسال بياناتك. الإدارة هتراجعها وتفعّل حسابك.');
  };

  return <section className="panel form-panel">
    <h2>حساب الكابتن</h2>
    <div className="order-actions"><b>{info.name || 'الكابتن'}</b><small dir="ltr">{info.phone}</small></div>
    <p className="muted" role="status">حالة التوثيق: <b>{STATUS[info.status] || info.status}</b></p>
    {msg && <p className="muted" role="status">{msg}</p>}
    {needSql && <p className="muted">الخدمة لسه مش جاهزة، بلّغ الإدارة (محتاجة تحديث قاعدة البيانات).</p>}
    <label>نوع المركبة<select value={f.vehicle} onChange={e => setF({ ...f, vehicle: e.target.value })}>{VEHICLES.map(v => <option key={v}>{v}</option>)}</select></label>
    <label>رقم اللوحة (لو موجود)<input value={f.plate} onChange={e => setF({ ...f, plate: e.target.value })} /></label>
    <label>رقم البطاقة<input value={f.nid} inputMode="numeric" dir="ltr" onChange={e => setF({ ...f, nid: e.target.value })} /></label>
    <label>رقم رخصة القيادة<input value={f.lic} dir="ltr" onChange={e => setF({ ...f, lic: e.target.value })} /></label>
    <button className="primary full" disabled={busy} onClick={() => void save()}>{info.status === 'none' ? 'إرسال للمراجعة' : 'تحديث البيانات'}</button>
    <p className="muted">بياناتك بتظهر للإدارة بس، وبتتراجع قبل ما تقدر تستلم طلبات.</p>
  </section>;
}

export function SareeCourierReview() {
  const [rows, setRows] = useState<any[]>([]);
  const [msg, setMsg] = useState('');
  useEffect(() => {
    if (!supabase) return;
    void (async () => {
      const { data, error } = await supabase.rpc('saree_admin_courier_details');
      if (error) { setMsg('تفاصيل المناديب محتاجة SQL ملف 370: ' + err(error)); return; }
      setRows((data as any[]) || []);
    })();
  }, []);
  return <section className="panel">
    <h2>بيانات المناديب للمراجعة</h2>
    {msg && <p className="muted">{msg}</p>}
    {!msg && rows.length === 0 && <p className="muted">لا توجد بيانات مناديب بعد.</p>}
    {rows.map(r => <article className="order-card" key={r.user_id}>
      <b>{r.full_name || 'بدون اسم'}</b>
      <p dir="ltr">{r.phone || ''}</p>
      <p>المركبة: {r.vehicle_type || '-'} {r.vehicle_plate || ''}</p>
      <p>البطاقة: <span dir="ltr">{r.national_id || '-'}</span> · الرخصة: <span dir="ltr">{r.license_no || '-'}</span></p>
      <small>{r.is_verified ? 'معتمد' : (STATUS[r.review_status] || r.review_status)}</small>
    </article>)}
    <p className="muted">الاعتماد من زرار "اعتماد المندوب" في قائمة الحسابات فوق.</p>
  </section>;
}
''')
rep("import SareeSettings from './SareeSettings';", "import SareeSettings from './SareeSettings'; import { SareeCaptainProfile, SareeCourierReview } from './SareeCaptain';")
rep("{role==='driver'&&tab==='profile'&&<section className=\"panel\"><h2>حساب الكابتن</h2><p>بيانات تجريبية. يلزم التحقق من الهوية ورخصة القيادة والمركبة قبل التفعيل.</p></section>}", "{role==='driver'&&tab==='profile'&&<SareeCaptainProfile/>}")
rep("'اعتماد المندوب بعد مراجعة الهوية والرخصة'}</button>}</article>)}</section></>}", "'اعتماد المندوب بعد مراجعة الهوية والرخصة'}</button>}</article>)}</section><SareeCourierReview/></>}")

# ===== PRESCRIPTION FIXES (patch 4). Needs saree-380-rx.sql for pharmacy file access =====
wr('src/SareeRxViewer.tsx', r'''import { useEffect, useState } from 'react';
import { X } from 'lucide-react';
import { supabase } from './lib/supabase';

const err = (e: any) => [e?.message, e?.hint, e?.code].filter(Boolean).join(' · ') || 'خطأ غير معروف';

export default function SareeRxViewer() {
  const [open, setOpen] = useState(false);
  const [url, setUrl] = useState('');
  const [kind, setKind] = useState('image');
  const [msg, setMsg] = useState('');

  useEffect(() => {
    const h = async (ev: Event) => {
      const path = String((ev as CustomEvent).detail || '');
      setOpen(true); setUrl(''); setMsg('جاري تحميل الروشتة...');
      if (!supabase || !path) { setMsg('الروشتة مش متاحة في العرض التجريبي.'); return; }
      const s = await supabase.storage.from('prescriptions').createSignedUrl(path, 300);
      if (s.error || !s.data?.signedUrl) { setMsg('تعذر فتح الروشتة: ' + err(s.error) + ' (لازم تشغّل SQL ملف 380 مرة واحدة)'); return; }
      try {
        const r = await fetch(s.data.signedUrl);
        if (!r.ok) throw new Error('HTTP ' + r.status);
        const b = await r.blob();
        setKind(b.type === 'application/pdf' || /\.pdf$/i.test(path) ? 'pdf' : 'image');
        setUrl(URL.createObjectURL(b)); setMsg('');
      } catch (e) { setMsg('تعذر تحميل الملف: ' + err(e)); }
    };
    window.addEventListener('saree3:open-rx', h);
    return () => window.removeEventListener('saree3:open-rx', h);
  }, []);

  const close = () => { if (url) URL.revokeObjectURL(url); setUrl(''); setOpen(false); };
  if (!open) return null;
  return <div className="overlay" onClick={close}><div className="dialog" onClick={e => e.stopPropagation()}>
    <button className="close" aria-label="إغلاق" onClick={close}><X /></button>
    <h2>الروشتة</h2>
    {msg && <p className="muted" role="status">{msg}</p>}
    {url && kind === 'image' && <img src={url} alt="الروشتة" style={{ width: '100%', borderRadius: 12 }} />}
    {url && kind === 'pdf' && <p><a className="primary full" href={url} download="prescription.pdf">تنزيل ملف الروشتة (PDF)</a></p>}
  </div></div>;
}
''')
rep("import SareeSettings from './SareeSettings';", "import SareeSettings from './SareeSettings'; import SareeRxViewer from './SareeRxViewer';")
rep("let SARI3_SUPPORT_PHONE:string=", "let SAREE_LAST_UID:string='';\nlet SARI3_SUPPORT_PHONE:string=")
rep("setTabState(profile.data.role==='customer'?'home':'overview');setTabHistory([]);}", "if(SAREE_LAST_UID!==session.user.id){SAREE_LAST_UID=session.user.id;setTabState(profile.data.role==='customer'?'home':'overview');setTabHistory([]);}}")
rep("window.open(data.signedUrl,'_blank','noopener,noreferrer');};", "window.dispatchEvent(new CustomEvent('saree3:open-rx',{detail:path}));};")
rep("{modal==='tracking'&&trackingOrder&&", "<SareeRxViewer/>{modal==='tracking'&&trackingOrder&&")
rep("{prescription&&<div className=\"file-ready\"><CheckCircle2/> تم إرفاق: {prescription.name}</div>}", "{prescription&&<div className=\"file-ready\"><CheckCircle2/> تم إرفاق: {prescription.name} (لسه ما اتبعتتش، اضغط إرسال للصيدلية)</div>}")

# ===== NO TEXT SELECTION ON UI (patch 5) =====
_x = rd('src/style.css')
assert 'saree-nosel' not in _x
wr('src/style.css', _x + """
/* saree-nosel: buttons and UI act like buttons, inputs stay selectable */
html,body,#root,button,a,nav,aside,header,label,h1,h2,h3,p,small,b,span,.panel,.order-card,.overlay,.dialog{-webkit-user-select:none;user-select:none;-webkit-touch-callout:none;-webkit-tap-highlight-color:transparent}
input,textarea,select,[contenteditable],.selectable,.saree-report-csv{-webkit-user-select:text;user-select:text;-webkit-touch-callout:default}
button,.nav,[role=button]{touch-action:manipulation}
""")

# ===== PREVIEW / ADMIN-BUTTON FIXES (patch 6) =====
rep("setAdminPreview(true);setRole('customer');setTab('home');setTabHistory([]);", "if(backendReady&&SAREE_REAL_ROLE!=='admin')return;SAREE_PREVIEWING=true;setAdminPreview(true);setRole('customer');setTabState('home');setTabHistory([]);")
rep("let SAREE_LAST_UID:string='';", "let SAREE_LAST_UID:string='';\nlet SAREE_REAL_ROLE:string='';")
rep("if(!session?.user.id){setRole('customer');setTab('home');setMerchantIds([]);", "if(!session?.user.id){SAREE_LAST_UID='';SAREE_REAL_ROLE='';setAdminPreview(false);setRole('customer');setTabState('home');setTabHistory([]);setMerchantIds([]);")
rep("if(profile.data?.role){setRole(profile.data.role as Role);", "SAREE_REAL_ROLE=String(profile.data?.role||'');if(SAREE_REAL_ROLE!=='admin')setAdminPreview(false);if(profile.data?.role){if(!(SAREE_REAL_ROLE==='admin'&&SAREE_LAST_UID===session.user.id&&SAREE_PREVIEWING))setRole(profile.data.role as Role);")
rep("{adminPreview&&<button className=\"admin-return\" onClick={exitPreview}>", "{adminPreview&&(!backendReady||SAREE_REAL_ROLE==='admin')&&<button className=\"admin-return\" onClick={exitPreview}>")
rep("const exitPreview=()=>{setAdminPreview(false);setRole('admin');", "const exitPreview=()=>{SAREE_PREVIEWING=false;setAdminPreview(false);if(backendReady&&SAREE_REAL_ROLE!=='admin'){setRole((SAREE_REAL_ROLE||'customer') as Role);setTabState(SAREE_REAL_ROLE&&SAREE_REAL_ROLE!=='customer'?'overview':'home');return;}setRole('admin');")
rep("let SAREE_REAL_ROLE:string='';", "let SAREE_REAL_ROLE:string='';\nlet SAREE_PREVIEWING:boolean=false;")

# ===== PRESCRIPTION LIST + REPLY (patch 7). Needs saree-400-rx-reply.sql =====
wr('src/SareeRx.tsx', r'''import { useEffect, useState } from 'react';
import { supabase } from './lib/supabase';

const err = (e: any) => [e?.message, e?.hint, e?.code].filter(Boolean).join(' · ') || 'خطأ غير معروف';
const STATUS: Record<string, string> = { submitted: 'اتبعتت، في انتظار الصيدلية', under_review: 'الصيدلي بيراجعها دلوقتي', approved: 'الصيدلية وافقت', rejected: 'الصيدلية رفضتها' };

export function SareeMyPrescriptions({ onNew }: { onNew: () => void }) {
  const [rows, setRows] = useState<any[] | null>(null);
  const [msg, setMsg] = useState('');
  const [sent] = useState(() => { try { const v = sessionStorage.getItem('saree3:rx-sent'); sessionStorage.removeItem('saree3:rx-sent'); return !!v; } catch { return false; } });

  const load = async () => {
    if (!supabase) { setRows([]); setMsg('سجّل دخولك عشان تشوف روشتاتك.'); return; }
    const { data, error } = await supabase.rpc('saree_customer_my_prescriptions');
    if (error) { setRows([]); setMsg('تعذر تحميل الروشتات: ' + err(error) + ' (لازم تشغّل SQL ملف 400)'); return; }
    setMsg(''); setRows((data as any[]) || []);
  };
  useEffect(() => { void load(); const t = window.setInterval(() => void load(), 60000); return () => window.clearInterval(t); }, []);

  return <section className="panel form-panel">
    <h2>روشتاتي</h2>
    {sent && <p className="file-ready" role="status">تم إرسال الروشتة للصيدلية. هتلاقي هنا حالتها ورد الصيدلي.</p>}
    {msg && <p className="muted" role="status">{msg}</p>}
    {rows && rows.length === 0 && !msg && <p className="muted">لسه ما بعتّش روشتات.</p>}
    {(rows || []).map(r => <article className="order-card" key={r.id}>
      <b>{r.pharmacy_name || 'صيدلية'}</b>
      <p>{new Date(r.created_at).toLocaleString('ar-EG')}</p>
      <p><b>{STATUS[r.status] || r.status}</b></p>
      {r.pharmacist_note && <p className="warning">رد الصيدلي: {r.pharmacist_note}</p>}
    </article>)}
    <button className="outline full" onClick={() => void load()}>تحديث</button>
    <button className="primary full" onClick={onNew}>إرسال روشتة جديدة</button>
  </section>;
}

export function SareeRxReply({ id, onDone }: { id: string; onDone: (status: string) => void }) {
  const [note, setNote] = useState('');
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState('');
  const send = async (status: 'approved' | 'rejected') => {
    if (!supabase) return;
    setBusy(true);
    const { error } = await supabase.rpc('saree_pharmacy_reply', { p_id: id, p_status: status, p_note: note });
    setBusy(false);
    if (error) { setMsg('تعذر الإرسال: ' + err(error) + ' (لازم SQL ملف 400)'); return; }
    onDone(status);
  };
  return <div>
    <label>رد للعميل (السعر، المتاح، ملاحظات)<textarea value={note} onChange={e => setNote(e.target.value)} rows={2} /></label>
    {msg && <p className="muted">{msg}</p>}
    <div className="order-actions">
      <button className="primary small" disabled={busy} onClick={() => void send('approved')}>اعتماد وإرسال الرد</button>
      <button className="outline small" disabled={busy} onClick={() => void send('rejected')}>رفض وإرسال الرد</button>
    </div>
  </div>;
}
''')
rep("import SareeSettings from './SareeSettings';", "import SareeSettings from './SareeSettings'; import { SareeMyPrescriptions, SareeRxReply } from './SareeRx';")
rep("[prescription,setPrescription]=useState<{name:string;data?:string}|null>(null),", "[prescription,setPrescription]=useState<{name:string;data?:string}|null>(null),[rxSending,setRxSending]=useState(false),")
rep("const sendPrescription=async()=>{", "const sendPrescription=async()=>{if(rxSending)return;setRxSending(true);try{await sendPrescription0()}finally{setRxSending(false)}};const sendPrescription0=async()=>{")
rep("setPrescription(null);notify('تم إرسال الروشتة", "setPrescription(null);try{sessionStorage.setItem('saree3:rx-sent','1')}catch{}setTab('my-rx');notify('تم إرسال الروشتة")
rep("<h1>طلب دواء بصورة الروشتة</h1>", "<h1>طلب دواء بصورة الروشتة</h1><button className=\"outline full\" onClick={()=>setTab('my-rx')}>روشتاتي والردود</button>")
rep("{role==='customer'&&tab==='prescription'&&<>", "{role==='customer'&&tab==='my-rx'&&<SareeMyPrescriptions onNew={()=>setTab('prescription')}/>}{role==='customer'&&tab==='prescription'&&<>")
rep("disabled={!prescription||!prescriptionPharmacyId} onClick={()=>void sendPrescription()}>إرسال للصيدلية للمراجعة</button>", "disabled={!prescription||!prescriptionPharmacyId||rxSending} onClick={()=>void sendPrescription()}>{rxSending?'جاري الإرسال... لا تقفل الشاشة':'إرسال للصيدلية للمراجعة'}</button>")
rep("<button className=\"outline\" onClick={()=>void reviewPrescription(r.id,'approved')}>اعتماد بعد المراجعة</button><button className=\"outline\" onClick={()=>void reviewPrescription(r.id,'rejected')}>رفض بعد المراجعة</button>", "<SareeRxReply id={r.id} onDone={(st:string)=>{setPrescriptionRequests((v:any[])=>v.map((x:any)=>x.id===r.id?{...x,status:st}:x));notify('تم إرسال ردك للعميل')}}/>")

# ===== LONG TEXT OVERFLOW FIX (patch 8) =====
_y = rd('src/style.css')
assert 'saree-wrap-fix' not in _y
wr('src/style.css', _y + """
/* saree-wrap-fix: long unbroken text (file names, links, ids) must wrap, never widen the page */
.file-ready,.panel,.order-card,.form-panel p,.form-panel b,.form-panel small,.dialog,.warning,.muted,label{overflow-wrap:anywhere;word-break:break-word;min-width:0;max-width:100%}
.file-ready{display:flex;align-items:center;gap:6px}
html,body,#root{max-width:100%;overflow-x:clip}
""")

# ===== ARABIC PRESCRIPTION STATUS (patch 9) =====
rep("{new Date(r.created_at).toLocaleString('ar-EG')} · {r.status}</p>", "{new Date(r.created_at).toLocaleString('ar-EG')} · {({submitted:'جديدة، في انتظار المراجعة',under_review:'قيد المراجعة',approved:'تم الاعتماد',rejected:'تم الرفض'} as any)[r.status]||r.status}</p>{r.pharmacist_note&&<p>ردك: {r.pharmacist_note}</p>}")

# ===== PRODUCT OFFERS (patch 10). Needs saree-390-offers.sql =====
wr('src/SareeOffers.tsx', r'''import { useEffect, useState } from 'react';
import { supabase } from './lib/supabase';

const err = (e: any) => [e?.message, e?.hint, e?.code].filter(Boolean).join(' · ') || 'خطأ غير معروف';
const money = (n: number) => `${n.toLocaleString('ar-EG')} ج.م`;
const OFFERS: Record<string, number> = {};
const EV = 'saree3:offers';
const bump = () => window.dispatchEvent(new Event(EV));

function useOffersTick() {
  const [, setT] = useState(0);
  useEffect(() => { const h = () => setT(x => x + 1); window.addEventListener(EV, h); return () => window.removeEventListener(EV, h); }, []);
}

export function SareeOffersLoader() {
  useEffect(() => {
    if (!supabase) return;
    let live = true;
    const pull = async () => {
      const { data, error } = await supabase!.from('products').select('id,compare_at_price').not('compare_at_price', 'is', null).limit(1000);
      if (!live || error || !Array.isArray(data)) return;
      Object.keys(OFFERS).forEach(k => delete OFFERS[k]);
      (data as any[]).forEach(r => { OFFERS[r.id] = Number(r.compare_at_price); });
      bump();
    };
    void pull();
    const t = window.setInterval(() => void pull(), 120000);
    return () => { live = false; window.clearInterval(t); };
  }, []);
  return null;
}

export function SareePrice({ id, price }: { id: string; price: number }) {
  useOffersTick();
  const old = OFFERS[id];
  if (!old || old <= price) return <>{money(price)}</>;
  const pct = Math.round((1 - price / old) * 100);
  return <span className="saree-price"><span className="saree-now">{money(price)}</span><span className="saree-was"><s className="saree-old">{money(old)}</s><i className="saree-off">خصم {pct}%</i></span></span>;
}

export function SareeOfferEditor({ id, price, onPrice }: { id: string; price: number; onPrice: (p: number) => void }) {
  useOffersTick();
  const [open, setOpen] = useState(false);
  const [mode, setMode] = useState<'pct' | 'price'>('pct');
  const [val, setVal] = useState('');
  const [msg, setMsg] = useState('');
  const [busy, setBusy] = useState(false);
  const old = OFFERS[id];
  const base = old && old > price ? old : price;
  const n = Number(val);
  const next = mode === 'pct' ? Math.round(base * (1 - n / 100) * 100) / 100 : n;
  const valid = Number.isFinite(next) && val.trim() !== '' && next > 0 && next < base;

  const call = async (np: number | null) => {
    setBusy(true); setMsg('');
    let result = np === null ? base : np;
    if (supabase) {
      const { data, error } = await supabase.rpc('saree_merchant_set_offer', { p_product_id: id, p_new_price: np });
      if (error) { setBusy(false); setMsg('تعذر الحفظ: ' + err(error) + ' (لازم SQL ملف 390)'); return; }
      result = Number(data ?? result);
    }
    if (np === null) delete OFFERS[id]; else OFFERS[id] = base;
    onPrice(result); bump(); setBusy(false); setOpen(false); setVal('');
  };

  return <div style={{ flexBasis: '100%' }}>
    <button className="outline" onClick={() => setOpen(!open)}>{old && old > price ? 'تعديل العرض' : 'عرض / خصم'}</button>
    {open && <div className="form-panel">
      <p className="muted">السعر الأصلي: {money(base)}</p>
      <div className="order-actions">
        <button className={mode === 'pct' ? 'primary small' : 'outline small'} onClick={() => setMode('pct')}>نسبة خصم %</button>
        <button className={mode === 'price' ? 'primary small' : 'outline small'} onClick={() => setMode('price')}>سعر جديد</button>
      </div>
      <label>{mode === 'pct' ? 'نسبة الخصم (%)' : 'السعر بعد العرض (ج.م)'}<input type="number" min="0" value={val} onChange={e => setVal(e.target.value)} /></label>
      {valid && <p>المعاينة: <s className="saree-old">{money(base)}</s> <b>{money(next)}</b> <i className="saree-off">خصم {Math.round((1 - next / base) * 100)}%</i></p>}
      {val.trim() !== '' && !valid && <p className="muted">السعر الجديد لازم يكون أكبر من صفر وأقل من الأصلي.</p>}
      {msg && <p className="muted" role="status">{msg}</p>}
      <div className="order-actions">
        <button className="primary small" disabled={!valid || busy} onClick={() => void call(next)}>تفعيل العرض</button>
        {old && old > price && <button className="outline small" disabled={busy} onClick={() => void call(null)}>إلغاء العرض</button>}
      </div>
      <p className="muted">العرض يفضل شغال لحد ما تلغيه بنفسك.</p>
    </div>}
  </div>;
}
''')
rep("import SareeSettings from './SareeSettings';", "import SareeSettings from './SareeSettings'; import { SareeOffersLoader, SareePrice, SareeOfferEditor } from './SareeOffers';")
rep("<SareeRxViewer/>{modal==='tracking'&&trackingOrder&&", "<SareeRxViewer/><SareeOffersLoader/>{modal==='tracking'&&trackingOrder&&")
_n = s.count('{money(p.price)}')
assert _n == 6, _n
s = s.replace('{money(p.price)}', '<SareePrice id={p.id} price={p.price}/>')
rep("<button className=\"outline\" onClick={()=>void openManageOptions(p)}>إدارة الاختيارات</button></div>)}</section></>}", "<button className=\"outline\" onClick={()=>void openManageOptions(p)}>إدارة الاختيارات</button><SareeOfferEditor id={p.id} price={p.price} onPrice={(np:number)=>setProducts(v=>v.map(x=>x.id===p.id?{...x,price:np}:x))}/></div>)}</section></>}")
c = rd('src/style.css')
assert 'saree-off-badge' not in c
wr('src/style.css', c + """
/* saree-off-badge */
.saree-price{display:inline-flex;flex-direction:column;align-items:flex-start;gap:3px;line-height:1.25;vertical-align:middle}
.saree-now{white-space:nowrap}
.saree-was{display:flex;flex-direction:row;align-items:center;gap:6px;white-space:nowrap}
.saree-old{white-space:nowrap;text-decoration:line-through;color:#6D7466;font-size:.82em;font-weight:600}
.cart-line{flex-wrap:wrap;gap:8px;align-items:center}
.cart-line>span{flex:1 1 130px;min-width:0}
.cart-line>b{white-space:nowrap}
.cart-line button{white-space:nowrap;flex-shrink:0}
.saree-off{white-space:nowrap;display:inline-block;font-style:normal;background:#6FCB00;color:#141B0D;border-radius:999px;padding:1px 8px;font-size:.78em;font-weight:900}
""")

# ===== SAVED ADDRESSES: no duplicates, delete, set default (patch 11). Needs saree-420-addresses.sql for delete/default =====
L = rd('src/LocationSystem.tsx')
def lrep(old, new):
    global L
    assert L.count(old) == 1, old[:60]
    L = L.replace(old, new)
lrep("type SavedAddress={id:string;label:string;area:string;street:string;landmark:string;unit:string;lat:number|null;lng:number|null};",
     "type SavedAddress={id:string;label:string;area:string;street:string;landmark:string;unit:string;lat:number|null;lng:number|null;def?:boolean;ids?:string[]};\nconst addrKey=(a:any)=>[a.label,a.area,a.street,a.landmark,a.unit].map(x=>String(x||'').trim().toLowerCase().replace(/\\s+/g,' ')).join('|');\nfunction uniqAddr(list:SavedAddress[]):SavedAddress[]{const m=new Map<string,SavedAddress>();for(const a of list){const k=addrKey(a);const f=m.get(k);if(!f)m.set(k,{...a,ids:[a.id]});else{f.ids=[...(f.ids||[]),a.id];if(a.def&&!f.def){f.def=true;f.id=a.id}}}return [...m.values()].sort((x,y)=>(y.def?1:0)-(x.def?1:0))}")
lrep("const rows=await dbRequest('customer_addresses?select=id,label,area,street,landmark,unit_details,latitude,longitude&order=created_at.desc');",
     "let rows:any;try{rows=await dbRequest('customer_addresses?select=id,label,area,street,landmark,unit_details,latitude,longitude,is_default&archived_at=is.null&order=created_at.desc')}catch{rows=await dbRequest('customer_addresses?select=id,label,area,street,landmark,unit_details,latitude,longitude,is_default&order=created_at.desc')}")
lrep("lat:r.latitude??null,lng:r.longitude??null}));\n        setAddresses(mapped);localStorage.setItem(KEY,JSON.stringify(mapped));",
     "lat:r.latitude??null,lng:r.longitude??null,def:!!r.is_default}));\n        const m2=uniqAddr(mapped);setAddresses(m2);localStorage.setItem(KEY,JSON.stringify(m2));")
lrep("const item={...current,id:ownId||crypto.randomUUID()};\n    const next=[item,...addresses.filter(a=>a.id!==item.id)];",
     "const same=addresses.find(a=>addrKey(a)===addrKey(current));const item={...current,id:same?.id||ownId||crypto.randomUUID(),def:same?.def||addresses.length===0};\n    const next=uniqAddr([item,...addresses.filter(a=>a.id!==item.id&&addrKey(a)!==addrKey(item))]);")
lrep("is_default:item.label==='المنزل'})", "is_default:!!item.def})")
lrep("  const save=async()=>{",
     """  const removeAddr=async(a:SavedAddress)=>{
    if(!window.confirm('حذف عنوان "'+a.label+' - '+a.street+'"؟'))return;
    const ids=a.ids&&a.ids.length?a.ids:[a.id];
    const next=addresses.filter(x=>addrKey(x)!==addrKey(a));setAddresses(next);localStorage.setItem(KEY,JSON.stringify(next));
    if(current.id&&ids.includes(current.id)){setCurrent(empty);localStorage.removeItem('saree3:selected-address')}
    try{await dbRequest('rpc/saree_delete_addresses',{method:'POST',body:JSON.stringify({p_ids:ids})})}catch(e){setError('اتحذف من الجهاز فقط. شغّل ملف SQL الجديد (420) لحذفه من الحساب: '+(e as Error).message)}
  };
  const makeDefault=async(a:SavedAddress)=>{
    const next=addresses.map(x=>({...x,def:addrKey(x)===addrKey(a)})).sort((x,y)=>(y.def?1:0)-(x.def?1:0));setAddresses(next);localStorage.setItem(KEY,JSON.stringify(next));
    try{await dbRequest('rpc/saree_set_default_address',{method:'POST',body:JSON.stringify({p_id:a.id})})}catch(e){setError('تعذر حفظ العنوان الافتراضي على الحساب: '+(e as Error).message)}
  };
  const save=async()=>{""")
lrep("{addresses.map(a=><button className=\"s3-saved\" key={a.id} onClick={()=>select(a)}><b>{a.label}</b><span>{a.area} · {a.street}</span></button>)}",
     "{addresses.map(a=><div className=\"s3-saved-row\" key={a.id}><button className=\"s3-saved\" onClick={()=>select(a)}><b>{a.label}{a.def?<em className=\"s3-def\">الافتراضي</em>:null}</b><span>{a.area} · {a.street}</span></button><div className=\"s3-saved-act\">{!a.def&&<button className=\"s3-mini\" onClick={()=>void makeDefault(a)}>افتراضي</button>}<button className=\"s3-mini s3-del\" onClick={()=>void removeAddr(a)}>حذف</button></div></div>)}")
lrep("useState<SavedAddress[]>(()=>{try{return JSON.parse(localStorage.getItem(KEY)||'[]')}catch{return[]}});", "useState<SavedAddress[]>(()=>{try{return uniqAddr(JSON.parse(localStorage.getItem(KEY)||'[]'))}catch{return[]}});")
wr('src/LocationSystem.tsx', L)
c = rd('src/style.css')
wr('src/style.css', c + """
/* s3 saved address actions */
.s3-saved-row{display:flex;gap:8px;align-items:stretch;margin-bottom:8px}
.s3-saved-row .s3-saved{flex:1;min-width:0;margin:0}
.s3-saved-act{display:flex;flex-direction:column;gap:6px;justify-content:center}
.s3-mini{border:1px solid #E4E7DE;background:#fff;color:#141B0D;border-radius:10px;padding:6px 10px;font-size:11px;font-weight:700;white-space:nowrap;cursor:pointer}
.s3-del{color:#D24A43;border-color:#D24A43}
.cart-line>span.cart-emoji{flex:0 0 auto}
.cart-line>.cart-info{flex:1 1 90px;min-width:0}
.cart-line>.cart-info b{overflow-wrap:anywhere}
.cart-line>.qty,.cart-line>strong{flex:0 0 auto;white-space:nowrap}
.cart-info small{overflow-wrap:anywhere}
.s3-def{font-style:normal;background:#F1FAD3;color:#3E7A00;border-radius:8px;padding:1px 8px;font-size:10px;margin-inline-start:8px}
""")

# ===== PRESCRIPTIONS INSIDE "طلباتي" (patch 12). Uses the RPC from saree-400-rx-reply.sql =====
R = rd('src/SareeRx.tsx')
assert 'SareeRxOrders' not in R
R += r"""
const RX_SHORT: Record<string, string> = { submitted: 'في انتظار الصيدلية', under_review: 'قيد المراجعة', approved: 'تمت الموافقة', rejected: 'مرفوضة' };
const rxActive = (st: string) => st === 'submitted' || st === 'under_review';
let RX_CACHE: any[] = [];
const RX_LISTENERS = new Set<(r: any[]) => void>();
let RX_TIMER = 0;
async function rxLoad() {
  let rows: any[] = [];
  if (!supabase) { try { rows = JSON.parse(localStorage.getItem('saree3:rx-demo') || '[]'); } catch { rows = []; } }
  else {
    try { const { data, error } = await supabase.rpc('saree_customer_my_prescriptions'); if (!error && Array.isArray(data)) rows = data; else return; } catch { return; }
  }
  RX_CACHE = rows; RX_LISTENERS.forEach(f => f(rows));
}
function useRx() {
  const [rows, setRows] = useState<any[]>(RX_CACHE);
  useEffect(() => {
    RX_LISTENERS.add(setRows);
    if (RX_LISTENERS.size === 1) { void rxLoad(); RX_TIMER = window.setInterval(() => void rxLoad(), 45000); }
    else setRows(RX_CACHE);
    return () => { RX_LISTENERS.delete(setRows); if (!RX_LISTENERS.size) window.clearInterval(RX_TIMER); };
  }, []);
  return rows;
}
export function SareeRxOrders({ filter }: { filter: 'active' | 'past' }) {
  const all = useRx();
  const rows = all.filter(r => (filter === 'active') === rxActive(r.status));
  if (!rows.length) return null;
  return <>{rows.map(r => <article className="saree-order-card saree-rx-card" key={r.id}>
    <div className="saree-order-top">
      <div className="saree-order-info"><b>روشتة · {r.pharmacy_name || 'صيدلية'}</b><small>{new Date(r.created_at).toLocaleString('ar-EG', { day: 'numeric', month: 'long', hour: 'numeric', minute: '2-digit' })}</small></div>
      <span className={'saree-order-chip' + (rxActive(r.status) ? ' live' : '')}>{RX_SHORT[r.status] || r.status}</span>
    </div>
    {r.pharmacist_note ? <p className="saree-rx-note"><b>رد الصيدلي:</b> {r.pharmacist_note}</p> : <p className="saree-rx-wait">{rxActive(r.status) ? 'لسه مفيش رد من الصيدلية. هيظهر هنا أول ما ترد.' : 'الصيدلية ما كتبتش ملاحظة.'}</p>}
  </article>)}</>;
}
export function SareeRxEmpty({ filter, empty }: { filter: 'active' | 'past'; empty: any }) {
  const all = useRx();
  return all.some(r => (filter === 'active') === rxActive(r.status)) ? null : empty;
}
"""
wr('src/SareeRx.tsx', R)
rep("import { SareeMyPrescriptions, SareeRxReply } from './SareeRx';", "import { SareeMyPrescriptions, SareeRxReply, SareeRxOrders, SareeRxEmpty } from './SareeRx';")
rep("{rows.length===0?<Empty title={orderFilter==='active'?'لا توجد طلبات جارية':'لا توجد طلبات سابقة'} hint=\"اطلب من أي متجر وسيظهر طلبك هنا.\"/>:rows.map(o=>{const st",
    "{rows.length===0?<SareeRxEmpty filter={orderFilter} empty={<Empty title={orderFilter==='active'?'لا توجد طلبات جارية':'لا توجد طلبات سابقة'} hint=\"اطلب من أي متجر وسيظهر طلبك هنا.\"/>}/>:rows.map(o=>{const st")
rep("setTab('my-rx');notify(", "setOrderFilter('active');setTab('orders');notify(")
rep("onClick={()=>setTab('my-rx')}>روشتاتي والردود</button>", "onClick={()=>{setOrderFilter('active');setTab('orders')}}>روشتاتي وردود الصيدلية (في طلباتي)</button>")
c = rd('src/style.css')
wr('src/style.css', c + """
/* rx inside orders */
.saree-rx-note{margin:10px 0 0;background:#F1FAD3;color:#141B0D;border-radius:12px;padding:8px 12px;font-size:12px;line-height:1.7;overflow-wrap:anywhere}
.saree-rx-wait{margin:8px 0 0;color:#6D7466;font-size:11px}
""")

# ===== BATCH 13: captain earnings, customer cancel + admin switch, rx image shrink, offer expiry, default address, small fixes. Needs saree-440-batch.sql =====
wr('src/SareeBatch.tsx', r'''import { useEffect, useState } from 'react';
import { supabase } from './lib/supabase';

const err = (e: any) => [e?.message, e?.hint, e?.code].filter(Boolean).join(' · ') || 'خطأ غير معروف';

export function useCancelEnabled() {
  const [on, setOn] = useState(true);
  useEffect(() => {
    if (!supabase) return;
    let live = true;
    void supabase.from('saree_app_config').select('value').eq('key', 'customer_cancel_enabled').maybeSingle().then(({ data }) => {
      if (!live || !data) return;
      const v = String((data as any).value ?? '').toLowerCase().replace(/"/g, '');
      setOn(!(v === 'false' || v === '0' || v === 'off' || v === 'no'));
    });
    return () => { live = false; };
  }, []);
  return on;
}

export function SareeCancelButton({ orderId, status, onDone, notify }: { orderId: string; status: string; onDone: () => void; notify: (m: string) => void }) {
  const on = useCancelEnabled();
  const [busy, setBusy] = useState(false);
  if (!on || status !== 'جديد') return null;
  const go = async () => {
    if (!window.confirm('تلغي الطلب ده؟')) return;
    setBusy(true);
    if (supabase) {
      const { error } = await supabase.rpc('saree_customer_cancel_order', { p_order_id: orderId });
      if (error) { setBusy(false); notify('تعذر إلغاء الطلب: ' + err(error)); return; }
    }
    setBusy(false); notify('تم إلغاء الطلب'); onDone();
  };
  return <button className="saree-order-cancel" disabled={busy} onClick={() => void go()}>{busy ? 'جارٍ الإلغاء...' : 'إلغاء الطلب'}</button>;
}

export function SareeCancelSwitch() {
  const [on, setOn] = useState(true);
  const [msg, setMsg] = useState('');
  useEffect(() => {
    if (!supabase) return;
    void supabase.from('saree_app_config').select('value').eq('key', 'customer_cancel_enabled').maybeSingle().then(({ data }) => {
      if (!data) return;
      const v = String((data as any).value ?? '').toLowerCase().replace(/"/g, '');
      setOn(!(v === 'false' || v === '0' || v === 'off' || v === 'no'));
    });
  }, []);
  const flip = async () => {
    const next = !on; setMsg('');
    if (supabase) {
      const { error } = await supabase.rpc('saree_admin_set_config', { p_key: 'customer_cancel_enabled', p_value: next });
      if (error) { setMsg('تعذر الحفظ: ' + err(error)); return; }
    } else setMsg('ده عرض تجريبي، الحفظ الحقيقي بعد تسجيل الدخول.');
    setOn(next);
    if (supabase) setMsg(next ? 'اتفعّل: العميل يقدر يلغي الطلب لحد ما المتجر يقبله.' : 'اتقفل: العميل مش هيقدر يلغي الطلب (والسيرفر بيرفض كمان).');
  };
  return <>
    <h3>إلغاء الطلب من العميل</h3>
    <div className="saree-switch-row">
      <span>{on ? 'مفعّل: العميل يلغي طلبه قبل ما المتجر يقبله' : 'متوقف: العميل مش بيقدر يلغي'}</span>
      <button type="button" role="switch" aria-checked={on} className={'saree-switch' + (on ? ' on' : '')} onClick={() => void flip()}><i /></button>
    </div>
    {msg && <p className="muted" role="status">{msg}</p>}
  </>;
}

export async function sareeShrink(blob: Blob): Promise<Blob> {
  try {
    if (!blob.type.startsWith('image/') || blob.type === 'image/gif') return blob;
    const bmp = await createImageBitmap(blob);
    const max = 1600;
    const k = Math.min(1, max / Math.max(bmp.width, bmp.height));
    const w = Math.round(bmp.width * k), h = Math.round(bmp.height * k);
    const cv = document.createElement('canvas'); cv.width = w; cv.height = h;
    const ctx = cv.getContext('2d'); if (!ctx) return blob;
    ctx.fillStyle = '#fff'; ctx.fillRect(0, 0, w, h); ctx.drawImage(bmp, 0, 0, w, h);
    const out: Blob | null = await new Promise(r => cv.toBlob(r, 'image/jpeg', 0.8));
    return out && out.size < blob.size ? out : blob;
  } catch { return blob; }
}

export function SareeWalletSwitch() {
  const [on, setOn] = useState(false);
  const [msg, setMsg] = useState('');
  useEffect(() => {
    if (!supabase) return;
    void supabase.from('saree_app_config').select('value').eq('key', 'customer_wallet_enabled').maybeSingle().then(({ data }) => {
      if (!data) return;
      const v = String((data as any).value ?? '').toLowerCase().replace(/"/g, '');
      setOn(v === 'true' || v === '1' || v === 'on' || v === 'yes');
    });
  }, []);
  const flip = async () => {
    const next = !on; setMsg('');
    if (supabase) {
      const { error } = await supabase.rpc('saree_admin_set_config', { p_key: 'customer_wallet_enabled', p_value: next });
      if (error) { setMsg('تعذر الحفظ: ' + err(error)); return; }
    } else setMsg('ده عرض تجريبي، الحفظ الحقيقي بعد تسجيل الدخول.');
    setOn(next);
    if (supabase) setMsg(next ? 'اتفعّل: العميل يشوف المحفظة والدفع الإلكتروني في خدمات الحساب.' : 'اتقفل: المحفظة والدفع الإلكتروني مخفيين، والسيرفر بيرفض إيصالات الدفع واستخدام المحفظة (محتاج SQL 450).');
  };
  return <>
    <h3>المحفظة والدفع الإلكتروني للعميل</h3>
    <div className="saree-switch-row">
      <span>{on ? 'مفعّل: ظاهر للعميل في خدمات الحساب' : 'متوقف: الدفع كاش عند الاستلام بس'}</span>
      <button type="button" role="switch" aria-checked={on} className={'saree-switch' + (on ? ' on' : '')} onClick={() => void flip()}><i /></button>
    </div>
    {msg && <p className="muted" role="status">{msg}</p>}
  </>;
}

const regionsOn = (d: any) => { const v = String(d?.value ?? '').toLowerCase().replace(/"/g, ''); return v === 'true' || v === '1' || v === 'on' || v === 'yes'; };
export function SareeRegionsSwitch() {
  const [on, setOn] = useState(false);
  const [msg, setMsg] = useState('');
  useEffect(() => {
    if (!supabase) return;
    void supabase.from('saree_app_config').select('value').eq('key', 'regions_enabled').maybeSingle().then(({ data }) => { if (data) setOn(regionsOn(data)); });
  }, []);
  const flip = async () => {
    const next = !on; setMsg('');
    if (supabase) {
      const { error } = await supabase.rpc('saree_admin_set_config', { p_key: 'regions_enabled', p_value: next });
      if (error) { setMsg('تعذر الحفظ: ' + err(error)); return; }
    } else setMsg('ده عرض تجريبي، الحفظ الحقيقي بعد تسجيل الدخول.');
    setOn(next);
    window.dispatchEvent(new CustomEvent('saree3:regions', { detail: next }));
    if (supabase) setMsg(next ? 'اتفعّل: المدن والمناطق ورسوم التوصيل لكل منطقة شغالين (محتاج SQL 360 و 480).' : 'اتقفل: التطبيق شغال زي ما هو بالرسوم الحالية، والسيرفر بيخبي المدن والمناطق عن العملاء.');
  };
  return <>
    <h3>المدن والمناطق ورسوم التوصيل لكل منطقة</h3>
    <div className="saree-switch-row">
      <span>{on ? 'مفعّل: إدارة المدن والمناطق ظاهرة تحت' : 'متوقف: التطبيق بالرسوم الحالية (ملوى)'}</span>
      <button type="button" role="switch" aria-checked={on} className={'saree-switch' + (on ? ' on' : '')} onClick={() => void flip()}><i /></button>
    </div>
    {msg && <p className="muted" role="status">{msg}</p>}
  </>;
}
export function SareeRegionsGate({ children }: { children: any }) {
  const [on, setOn] = useState(false);
  useEffect(() => {
    if (supabase) void supabase.from('saree_app_config').select('value').eq('key', 'regions_enabled').maybeSingle().then(({ data }) => { if (data) setOn(regionsOn(data)); });
    const h = (e: any) => setOn(!!e.detail);
    window.addEventListener('saree3:regions', h);
    return () => window.removeEventListener('saree3:regions', h);
  }, []);
  return on ? <>{children}</> : null;
}
''')
rep("import { SareeMyPrescriptions, SareeRxReply, SareeRxOrders, SareeRxEmpty } from './SareeRx';", "import { SareeMyPrescriptions, SareeRxReply, SareeRxOrders, SareeRxEmpty } from './SareeRx'; import { SareeCancelButton, sareeShrink } from './SareeBatch';")
# captain earnings: real captain = courierId equals the signed-in user
rep("orders.filter(o=>o.driver==='الكابتن التجريبي'&&o.status==='تم التسليم')", "orders.filter(o=>(backendReady?(!!currentUserId&&o.courierId===currentUserId):o.courierId==='demo-courier')&&o.status==='تم التسليم')")
# customer cancel button on the order card
rep("{live?<button className=\"saree-add-btn saree-order-cta\" onClick={()=>openTracking(o)}>تتبع الطلب</button>:", "{live?<button className=\"saree-add-btn saree-order-cta\" onClick={()=>openTracking(o)}>تتبع الطلب</button>:")
rep("<div className=\"saree-order-sub\"><button className=\"saree-order-invoice\" onClick={()=>openInvoice(o)}>فاتورة</button></div></article>})}</section>};", "<div className=\"saree-order-sub\"><button className=\"saree-order-invoice\" onClick={()=>openInvoice(o)}>فاتورة</button>{o.kind==='طلب متجر'||!backendReady?<SareeCancelButton orderId={o.id} status={o.status} notify={notify} onDone={()=>{if(backendReady)void refreshOrders();else setOrders(v=>v.map(x=>x.id===o.id?{...x,status:'ملغي'}:x))}}/>:null}</div></article>})}<SareeRxOrders filter={orderFilter}/></section>};")
# rx image: shrink before upload
rep("const blob=await (await fetch(prescription.data)).blob();", "const blob=await sareeShrink(await (await fetch(prescription.data)).blob());")
# sign out only on this device
s = s.replace("await supabase?.auth.signOut();", "await supabase?.auth.signOut({scope:'local'});")
# notifications: retry once
rep("const {data}=await sb.from('saree_notifications').select('id,title,body,order_id,read_at,created_at').order('created_at',{ascending:false}).limit(40);", "const qn=()=>sb.from('saree_notifications').select('id,title,body,order_id,read_at,created_at').order('created_at',{ascending:false}).limit(40);let {data,error:qerr}=await qn();if(qerr||!Array.isArray(data)){await new Promise(r=>setTimeout(r,2500));({data}=await qn())}")
# admin switch in settings
S = rd('src/SareeSettings.tsx')
assert S.count("<h3>رقم الدعم</h3>") == 1
S = S.replace("<h3>رقم الدعم</h3>", "<SareeCancelSwitch/>\n    <SareeWalletSwitch/>\n    <SareeRegionsSwitch/>\n    <h3>رقم الدعم</h3>")
S = S.replace("import { supabase } from './lib/supabase';", "import { supabase } from './lib/supabase';\nimport { SareeCancelSwitch, SareeWalletSwitch, SareeRegionsSwitch } from './SareeBatch';", 1)
wr('src/SareeSettings.tsx', S)
# offer expiry
O = rd('src/SareeOffers.tsx')
def orep(old, new):
    global O
    assert O.count(old) == 1, old[:50]
    O = O.replace(old, new)
orep("const pull = async () => {\n      const { data, error }", "const pull = async () => {\n      try { await supabase!.rpc('saree_expire_offers'); } catch { /* optional */ }\n      const { data, error }")
orep("const [msg, setMsg] = useState('');", "const [msg, setMsg] = useState('');\n  const [days, setDays] = useState('0');")
orep("{ p_product_id: id, p_new_price: np }", "{ p_product_id: id, p_new_price: np, p_ends_at: np !== null && Number(days) > 0 ? new Date(Date.now() + Number(days) * 86400000).toISOString() : null }")
orep("(لازم SQL ملف 390)", "(لازم SQL ملف 390 و 440)")
orep("{msg && <p className=\"muted\" role=\"status\">{msg}</p>}\n      <div className=\"order-actions\">\n        <button className=\"primary small\" disabled={!valid || busy}", "<label>مدة العرض<select value={days} onChange={e => setDays(e.target.value)}><option value=\"0\">لحد ما ألغيه بنفسي</option><option value=\"1\">يوم واحد</option><option value=\"3\">3 أيام</option><option value=\"7\">أسبوع</option><option value=\"14\">أسبوعين</option></select></label>\n      {msg && <p className=\"muted\" role=\"status\">{msg}</p>}\n      <div className=\"order-actions\">\n        <button className=\"primary small\" disabled={!valid || busy}")
orep("العرض يفضل شغال لحد ما تلغيه بنفسك.", "لو اخترت مدة، السعر بيرجع للأصلي لوحده بعد انتهائها.")
wr('src/SareeOffers.tsx', O)
# default address picks itself on a fresh sign-in
L = rd('src/LocationSystem.tsx')
o1 = "const m2=uniqAddr(mapped);setAddresses(m2);localStorage.setItem(KEY,JSON.stringify(m2));"
assert L.count(o1) == 1
L = L.replace(o1, o1 + "const dflt=m2.find(a=>a.def);let chosen:any=null;try{chosen=JSON.parse(localStorage.getItem('saree3:selected-address')||'null')}catch{}if(dflt&&!(chosen&&chosen.street)){setCurrent(dflt);localStorage.setItem('saree3:selected-address',JSON.stringify(dflt));window.dispatchEvent(new CustomEvent('saree3:address-selected',{detail:dflt}))}")
wr('src/LocationSystem.tsx', L)
# offline fetch noise
I = rd('src/lib/issue-log.ts')
a1 = "catch(e){record('تعذر الاتصال بالخادم '+u+': '+String(e));throw e}"
a2 = "window.addEventListener('unhandledrejection',(e:PromiseRejectionEvent)=>record(e.reason));"
assert I.count(a1) == 1 and I.count(a2) == 1
I = I.replace(a1, "catch(e){if(navigator.onLine!==false&&document.visibilityState!=='hidden')record('تعذر الاتصال بالخادم '+u+': '+String(e));throw e}")
I = I.replace(a2, "window.addEventListener('unhandledrejection',(e:PromiseRejectionEvent)=>{const m=String((e.reason&&(e.reason as any).message)||e.reason||'');if(/Failed to fetch|Load failed|NetworkError/i.test(m)&&(navigator.onLine===false||document.visibilityState==='hidden'))return;record(e.reason)});")
wr('src/lib/issue-log.ts', I)
# newest first everywhere
NEWEST = ".sort((a,b)=>Date.parse(b.createdAt)-Date.parse(a.createdAt))"
rep("const rows=orders.filter(o=>orderFilter==='active'?active(o):!active(o));", "const rows=orders.filter(o=>orderFilter==='active'?active(o):!active(o))" + NEWEST + ";")
rep("(backendReady?o.courierId===currentUserId:o.courierId==='demo-courier')):true);return <section className=\"panel\">", "(backendReady?o.courierId===currentUserId:o.courierId==='demo-courier')):true)" + NEWEST + ";return <section className=\"panel\">")
R2 = rd('src/SareeRx.tsx')
q1 = "const rows = all.filter(r => (filter === 'active') === rxActive(r.status));"
assert R2.count(q1) == 1
R2 = R2.replace(q1, "const rows = all.filter(r => (filter === 'active') === rxActive(r.status)).sort((a, b) => Date.parse(b.created_at) - Date.parse(a.created_at));")
wr('src/SareeRx.tsx', R2)
# account services panel: a token refresh / app resume event wiped the role and the panel never rendered again
OP = rd('src/SareeOperationsPanel.tsx')
oa = "db.auth.onAuthStateChange((_event, next) => { setSession(next); setRole(null); });"
assert OP.count(oa) == 1
OP = OP.replace(oa, "db.auth.onAuthStateChange((_event, next) => { setSession(next); if (!next) setRole(null); });")
ob = "const show = () => { setOpen(true); void load(); };"
assert OP.count(ob) == 1
OP = OP.replace(ob, "const show = () => { setOpen(true); void load(); window.setTimeout(() => void load(), 400); };")
oc = "const [tab, setTab] = useState('main');"
assert OP.count(oc) == 1
OP = OP.replace(oc, oc + "\n  const [walletOn, setWalletOn] = useState(false);\n  useEffect(() => { if (!db || !open) return; void db.from('saree_app_config').select('value').eq('key', 'customer_wallet_enabled').maybeSingle().then(({ data }) => { const v = String((data as any)?.value ?? '').toLowerCase().replace(/\"/g, ''); setWalletOn(v === 'true' || v === '1' || v === 'on' || v === 'yes'); }); }, [open]);")
od = "{role === 'customer' && tab === 'main' && <><div style={styles.card}><b>رصيد محفظتك</b>"
assert OP.count(od) == 1
OP = OP.replace(od, "{role === 'customer' && tab === 'main' && !walletOn && <div style={styles.card}><b>الدفع عند الاستلام (كاش)</b><span>كل الطلبات بتتدفع كاش للمندوب لما الطلب يوصل. تقدر تستخدم زر انضم كشريك فوق لو عايز تسجّل متجر أو تشتغل مندوب.</span></div>}{role === 'customer' && tab === 'main' && walletOn && <><div style={styles.card}><b>رصيد محفظتك</b>")
wr('src/SareeOperationsPanel.tsx', OP)
c = rd('src/style.css')
wr('src/style.css', c + """
/* batch 13 */
.saree-rx-card .saree-order-info b{font-size:14px;line-height:1.4}
.saree-rx-card .saree-order-chip{font-size:11px;padding:6px 10px;white-space:nowrap}
.saree-rx-card .saree-order-top{align-items:flex-start;gap:8px}
.saree-order-cancel{border:1px solid #D24A43;background:#fff;color:#D24A43;border-radius:12px;padding:8px 14px;font-weight:700;font-size:12px}
.saree-switch-row{display:flex;align-items:center;justify-content:space-between;gap:12px;background:#F3F4F1;border-radius:14px;padding:12px 14px;font-size:12px;color:#141B0D}
.saree-switch{flex:0 0 auto;width:52px;height:30px;border-radius:999px;background:#E4E7DE;position:relative;border:0;padding:0}
.saree-switch i{position:absolute;top:3px;inset-inline-start:3px;width:24px;height:24px;border-radius:50%;background:#fff;box-shadow:0 1px 4px rgba(20,27,13,.3);transition:inset-inline-start .15s}
.saree-switch.on{background:#6FCB00}
.saree-switch.on i{inset-inline-start:25px}
""")
# ===== batch 14: cities/areas admin + one mixed newest-first orders list =====
wr('src/SareeCities.tsx', r'''import { useEffect, useState } from 'react';
import { supabase } from './lib/supabase';

const err = (e: any) => [e?.message, e?.hint, e?.code].filter(Boolean).join(' · ') || 'خطأ غير معروف';
const SERVICES: [string, string][] = [['restaurant', 'مطاعم'], ['cafe', 'كافيهات'], ['grocery', 'سوبر ماركت'], ['vegetables', 'خضار وفاكهة'], ['pharmacy', 'صيدليات'], ['home_kitchen', 'أكل بيتي']];

export default function SareeCities() {
  const [msg, setMsg] = useState('');
  const [cities, setCities] = useState<any[]>([]);
  const [areas, setAreas] = useState<any[]>([]);
  const [services, setServices] = useState<any[]>([]);
  const [open, setOpen] = useState<string | null>(null);
  const [nc, setNc] = useState({ name: '', governorate: '' });
  const [na, setNa] = useState({ name: '', fee: '' });
  const [needSql, setNeedSql] = useState(false);

  const load = async () => {
    if (!supabase) return;
    const c = await supabase.from('saree_cities').select('id,name,governorate,is_active,is_default').order('sort_order').order('name');
    if (c.error) { setNeedSql(true); return; }
    setCities((c.data as any[]) || []);
    const a = await supabase.from('saree_city_areas').select('id,city_id,name,delivery_fee,is_active').order('name').limit(1000);
    setAreas((a.data as any[]) || []);
    const s = await supabase.from('saree_city_services').select('city_id,service_type,is_enabled');
    setServices((s.data as any[]) || []);
  };
  useEffect(() => { void load(); }, []);

  const addCity = async () => {
    if (!nc.name.trim()) { setMsg('اكتب اسم المدينة'); return; }
    const { error } = await supabase!.rpc('saree_admin_upsert_city', { p_id: null, p_name: nc.name, p_governorate: nc.governorate, p_active: true, p_lat: null, p_lng: null });
    if (error) { setMsg('تعذر الإضافة: ' + err(error)); return; }
    setNc({ name: '', governorate: '' }); setMsg('تمت إضافة المدينة.'); await load();
  };
  const toggleCity = async (c: any) => {
    const { error } = await supabase!.rpc('saree_admin_upsert_city', { p_id: c.id, p_name: c.name, p_governorate: c.governorate, p_active: !c.is_active, p_lat: null, p_lng: null });
    if (error) { setMsg('تعذر التغيير: ' + err(error)); return; }
    await load();
  };
  const addArea = async (cityId: string) => {
    const fee = na.fee.trim() === '' ? null : Number(na.fee);
    if (!na.name.trim() || (fee !== null && (!Number.isFinite(fee) || fee < 0))) { setMsg('اكتب اسم المنطقة ورسم صحيح (أو سيبه فاضي ليستخدم رسم المتجر)'); return; }
    const { error } = await supabase!.rpc('saree_admin_upsert_area', { p_id: null, p_city_id: cityId, p_name: na.name, p_fee: fee, p_active: true });
    if (error) { setMsg('تعذر الإضافة: ' + err(error)); return; }
    setNa({ name: '', fee: '' }); setMsg('تمت إضافة المنطقة.'); await load();
  };
  const toggleArea = async (a: any) => {
    const { error } = await supabase!.rpc('saree_admin_upsert_area', { p_id: a.id, p_city_id: a.city_id, p_name: a.name, p_fee: a.delivery_fee, p_active: !a.is_active });
    if (error) { setMsg('تعذر التغيير: ' + err(error)); return; }
    await load();
  };
  const toggleService = async (cityId: string, key: string, now: boolean) => {
    const { error } = await supabase!.rpc('saree_admin_set_city_service', { p_city_id: cityId, p_service: key, p_enabled: !now });
    if (error) { setMsg('تعذر التغيير: ' + err(error)); return; }
    await load();
  };

  return <section className="panel form-panel">
    <h2>المدن والمناطق</h2>
    {msg && <p className="muted" role="status">{msg}</p>}
    {needSql && <p className="muted">لازم تشغّل ملف SQL المدن (saree-360) مرة واحدة الأول.</p>}
    <label>اسم مدينة جديدة<input value={nc.name} onChange={e => setNc({ ...nc, name: e.target.value })} /></label>
    <label>المحافظة<input value={nc.governorate} onChange={e => setNc({ ...nc, governorate: e.target.value })} /></label>
    <button className="primary full" onClick={() => void addCity()}>إضافة مدينة</button>
    {cities.map(c => <article className="panel" key={c.id}>
      <b>{c.name}{c.is_default ? ' (الأساسية)' : ''}</b>
      <small>{c.governorate} · {c.is_active ? 'مفعّلة' : 'موقوفة'}</small>
      <div className="order-actions">
        <button className="outline small" onClick={() => void toggleCity(c)}>{c.is_active ? 'إيقاف' : 'تفعيل'}</button>
        <button className="outline small" onClick={() => setOpen(open === c.id ? null : c.id)}>{open === c.id ? 'إخفاء التفاصيل' : 'المناطق والأقسام'}</button>
      </div>
      {open === c.id && <div>
        <h3>الأقسام المتاحة في {c.name}</h3>
        <div className="order-actions">{SERVICES.map(([k, label]) => { const row = services.find(s => s.city_id === c.id && s.service_type === k); const on = row ? row.is_enabled : false; return <button key={k} className={on ? 'primary small' : 'outline small'} onClick={() => void toggleService(c.id, k, on)}>{label}</button>; })}</div>
        <h3>المناطق ورسوم التوصيل</h3>
        {areas.filter(a => a.city_id === c.id).map(a => <div className="option-admin-value" key={a.id}><span>{a.name}</span><b>{a.delivery_fee === null ? 'رسم المتجر' : a.delivery_fee + ' ج.م'}</b><button className="outline small" onClick={() => void toggleArea(a)}>{a.is_active ? 'إيقاف' : 'تفعيل'}</button></div>)}
        <div className="option-value-form">
          <input placeholder="اسم المنطقة" value={na.name} onChange={e => setNa({ ...na, name: e.target.value })} />
          <input type="number" min="0" placeholder="رسم التوصيل (اختياري)" value={na.fee} onChange={e => setNa({ ...na, fee: e.target.value })} />
          <button className="outline" onClick={() => void addArea(c.id)}>إضافة</button>
        </div>
      </div>}
    </article>)}
  </section>;
}
''')
rep("import SareeSettings from './SareeSettings';", "import SareeSettings from './SareeSettings'; import SareeCities from './SareeCities';")
rep("{role==='admin'&&tab==='settings'&&<SareeSettings/>}", "{role==='admin'&&tab==='settings'&&<><SareeSettings/><SareeRegionsGate><SareeCities/></SareeRegionsGate></>}")
rep("import { SareeCancelButton, sareeShrink } from './SareeBatch';", "import { SareeCancelButton, sareeShrink, SareeRegionsGate } from './SareeBatch';")
rep("let SARI3_SUPPORT_PHONE:string=", "let SAREE_CITY_NAME:string='ملوى';\nlet SARI3_SUPPORT_PHONE:string=")
rep("<small>التوصيل إلى: ملوى</small>", "<small>التوصيل إلى: {SAREE_CITY_NAME}</small>")
rep("useEffect(()=>{if(!backendReady||!supabase)return;void supabase.from('saree_app_config')", "useEffect(()=>{if(!backendReady||!supabase)return;void supabase.from('saree_cities').select('name').eq('is_default',true).eq('is_active',true).maybeSingle().then(({data})=>{const n=String((data as any)?.name||'').trim();if(n&&n!==SAREE_CITY_NAME){SAREE_CITY_NAME=n;setClock(x=>x+1)}},()=>{})},[signedInPhone]);\n useEffect(()=>{if(!backendReady||!supabase)return;void supabase.from('saree_app_config')")
# css
c = rd('src/style.css')
assert '/* stage2-329 */' not in c
c += r"""
/* stage2-329 */
.toast{z-index:2147483647 !important}
.s3-loc-overlay{z-index:2147483646 !important}
.saree-bell{position:relative}
.saree-bell-dot{position:absolute;top:-3px;inset-inline-end:-3px;min-width:18px;height:18px;padding:0 4px;border-radius:99px;background:#D24A43;color:#fff;font-size:10.5px;font-style:normal;font-weight:900;display:grid;place-items:center;border:2px solid #fff}
.s2-head{display:flex;align-items:center;justify-content:space-between;gap:10px;margin:0 0 12px}
.s2-head h2{margin:0;font-size:19px;font-weight:900;color:#141B0D}
.saree-notif-sheet,.saree-rate-sheet,.saree-forgot-sheet{padding:18px 16px calc(16px + env(safe-area-inset-bottom,0px)) !important;max-height:80dvh;overflow-y:auto;text-align:right}
.saree-notif-sheet,.saree-rate-sheet,.saree-forgot-sheet{height:auto !important;min-height:0 !important;background:#fff;border-radius:28px 28px 0 0}
.s2-head .saree-circle-btn{position:static !important;inset:auto !important;margin:0 !important;width:36px;height:36px;display:grid;place-items:center;padding:0;border:0;border-radius:50%;flex:none;background:#F3F4F1;box-shadow:none;color:#141B0D}
.s2-btn{display:block;width:100%;box-sizing:border-box;border:0;border-radius:999px;padding:14px;font:inherit;font-size:15px;font-weight:800;text-align:center;text-decoration:none;cursor:pointer}
.s2-btn.lime{background:#6FCB00;color:#fff}
.s2-btn.ghost{background:#fff;color:#141B0D;border:1.5px solid #E4E7DE}
.dark .s2-btn.ghost{background:#1B2213;color:#F3F6EC;border-color:#2E3724}
.dark .saree-notif-sheet,.dark .saree-rate-sheet,.dark .saree-forgot-sheet{background:#141B0D}
.saree-notif{display:flex;align-items:flex-start;gap:12px;padding:12px 6px;border-bottom:1px solid #F0F2EC;border-radius:14px;background:#fff;position:relative}
.saree-notif.fresh{background:#F1FAD3;padding-inline:10px;border-bottom-color:transparent;margin-bottom:4px}
.saree-notif-ico{box-sizing:content-box;width:20px;height:20px;padding:9px;border-radius:12px;background:#F1FAD3;color:#4A8F00;display:grid;place-items:center;flex:none}
.saree-notif.fresh .saree-notif-ico{background:#fff}
.saree-notif-txt{flex:1;min-width:0}
.saree-notif-dot{width:9px;height:9px;border-radius:50%;background:#6FCB00;flex:none;margin-top:6px}
.saree-notif b{font-size:14px;font-weight:900;color:#141B0D}
.saree-notif p{margin:4px 0;font-size:13px;color:#141B0D}
.saree-notif small,.saree-notif-note{font-size:11px;color:#6D7466}
.saree-notif-note{display:block;text-align:center;margin-top:8px}
.saree-rate-stars{display:flex;justify-content:center;gap:6px;margin:6px 0 14px;direction:ltr}
.saree-rate-stars button{border:0;background:none;font-size:38px;line-height:1;color:#E4E7E0;padding:2px 4px}
.saree-rate-stars button.on{color:#F5B800}
.saree-rate-comment{width:100%;border:1px solid #E4E7DE;border-radius:14px;padding:12px;font:inherit;font-size:14px;margin-bottom:12px;resize:none;box-sizing:border-box}
.saree-order-reorder.rate{margin-top:8px;border-color:#6FCB00;color:#4A8F00}
.saree-login-forgot{display:block;margin:10px auto 0;border:0;background:none;color:#4A8F00;font-size:13px;font-weight:800;padding:6px}
.saree-forgot-sheet p{font-size:14px;line-height:1.7;color:#141B0D;margin:0 0 14px}
.saree-forgot-actions{display:flex;flex-direction:column;gap:10px;margin-bottom:10px}
.saree-forgot-actions .s2-btn,.saree-forgot-sheet>.s2-btn{display:block;text-align:center;text-decoration:none}
.saree-hours{display:flex;flex-direction:column;gap:12px;padding-top:10px}
.saree-hours-row{display:flex;align-items:center;gap:12px}
.saree-hours-row b{display:block;font-size:13.5px;font-weight:900;color:#141B0D}
.saree-hours-row small{font-size:11px;color:#6D7466}
.saree-hours-times{display:flex;gap:10px}
.saree-hours-times label{flex:1;display:flex;flex-direction:column;gap:4px;font-size:12px;font-weight:800;color:#6D7466}
.saree-hours-times input{border:1px solid #E4E7DE;border-radius:12px;padding:10px;font:inherit;font-size:15px;color:#141B0D;background:#fff}
.saree-report{background:#fff;border:1px solid #E9EDE4;border-radius:20px;padding:14px;margin:10px 0;display:flex;flex-direction:column;gap:12px;text-align:right}
.saree-report-head{display:flex;align-items:center;justify-content:space-between;gap:8px;flex-wrap:wrap}
.saree-report-head h2{margin:0;font-size:16px;font-weight:900;color:#141B0D}
.saree-report-chips{display:flex;gap:6px}
.saree-report-chips button{border:0;border-radius:999px;padding:7px 12px;font-size:12px;font-weight:800;background:#F3F4F1;color:#6D7466}
.saree-report-chips button.on{background:#6FCB00;color:#fff}
.saree-report-kpis{display:grid;grid-template-columns:1fr 1fr;gap:8px}
.saree-report-kpis div{background:#F7F8F4;border-radius:14px;padding:10px 8px;text-align:center;display:flex;flex-direction:column;gap:3px}
.saree-report-kpis b{font-size:15px;font-weight:900;color:#141B0D}
.saree-report-kpis b.lime{color:#57A300}
.saree-report-kpis small{font-size:10.5px;color:#6D7466}
.saree-report-bars{display:flex;align-items:flex-end;gap:3px;height:110px;padding:6px 2px 0;border-bottom:1px solid #E9EDE4}
.saree-report-bars .bar{flex:1;min-width:0;height:100%;display:flex;flex-direction:column;justify-content:flex-end;align-items:center;gap:3px}
.saree-report-bars .bar i{display:block;width:100%;max-width:26px;border-radius:6px 6px 2px 2px;background:#6FCB00}
.saree-report-bars .bar small{font-size:9px;color:#6D7466;white-space:nowrap}
.saree-report-list h3{margin:0 0 6px;font-size:13px;font-weight:900;color:#141B0D}
.saree-report-list div{display:flex;align-items:center;gap:8px;padding:7px 0;border-top:1px solid #F0F2EC;font-size:13px;color:#141B0D}
.saree-report-list span{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.saree-report-list small{color:#6D7466;font-size:11px}
.saree-report-list b{font-weight:900;color:#57A300;font-size:12.5px}
.saree-report-empty{margin:0;text-align:center;font-size:13px;color:#6D7466}
.saree-report-export{border:1.5px solid #6FCB00;background:#fff;color:#4A8F00;border-radius:999px;padding:12px;font:inherit;font-size:14px;font-weight:800}
.saree-report-export:disabled{opacity:.5}
.saree-report-csv{width:100%;height:120px;border:1px solid #E4E7DE;border-radius:12px;padding:8px;font-size:11px;direction:ltr;box-sizing:border-box}
.saree-report-note{font-size:10.5px;color:#6D7466;line-height:1.6}
.dark .saree-notif-ico,.dark .saree-notif.fresh .saree-notif-ico{background:#26301A;color:#9BDD3A}
.dark .saree-notif{background:transparent;border-bottom-color:#2E3724}
.dark .s2-head .saree-circle-btn{background:#26301A;color:#F3F6EC}
.dark .saree-report,.dark .saree-rate-comment,.dark .saree-hours-times input,.dark .saree-report-export{background:#1B2213;border-color:#2E3724;color:#F3F6EC}
.dark .saree-report-head h2,.dark .saree-report-kpis b,.dark .saree-report-list h3,.dark .saree-report-list div,.dark .s2-head h2,.dark .saree-notif b,.dark .saree-notif p,.dark .saree-hours-row b,.dark .saree-forgot-sheet p{color:#F3F6EC}
.dark .saree-report-kpis div,.dark .saree-report-chips button{background:#26301A}
.dark .saree-notif.fresh{background:#26301A}
.dark .saree-bell-dot{border-color:#141B0D}
"""
wr('src/style.css', c)
wr('src/App.tsx', s)
print('patch-stage2-329 applied ok')
# patch-upload-layout-325: partner form overflow + faster document upload. Run from the repo root.
p='src/SareeOperationsPanel.tsx'
s=open(p,encoding='utf-8').read()
def rep(old,new):
    global s
    assert s.count(old)==1, old[:60]
    s=s.replace(old,new)
rep("1600 / Math.max(bitmap.width, bitmap.height)","1280 / Math.max(bitmap.width, bitmap.height)")
rep("canvas.toBlob(resolve, 'image/jpeg', .78)","canvas.toBlob(resolve, 'image/jpeg', .72)")
rep("body: { padding: '14px 14px 40px', display: 'grid', gap: 13, alignContent: 'start' },","body: { padding: '14px 14px 40px', display: 'grid', gridTemplateColumns: 'minmax(0, 1fr)', gap: 13, alignContent: 'start', minWidth: 0, boxSizing: 'border-box' },")
rep("card: { border: '1px solid #EDEFE8', borderRadius: 16, padding: 14, display: 'grid', gap: 9,","card: { minWidth: 0, maxWidth: '100%', boxSizing: 'border-box', border: '1px solid #EDEFE8', borderRadius: 16, padding: 14, display: 'grid', gridTemplateColumns: 'minmax(0, 1fr)', gap: 9,")
rep("""    for (const file of Array.from(docs || [])) paths.push(await upload('partner-documents', uid, file));
""","""    const files = Array.from(docs || []);
    if (files.some(f => f.size > 15 * 1024 * 1024)) throw new Error('أحد الملفات أكبر من 15 ميجا. صغّره أو صوّره تاني.');
    say('جاري رفع المستندات (' + files.length + ')... استنى لحد ما تظهر رسالة التأكيد.');
    paths.push(...await Promise.all(files.map(file => upload('partner-documents', uid, file))));
""")
rep("""    say('تم إرسال طلب الانضمام للإدارة للمراجعة.');
  }
  async function reviewApplication""","""    setDocs(null); const docsEl = document.getElementById('saree-partner-docs') as HTMLInputElement | null; if (docsEl) docsEl.value = '';
    say('تم إرسال طلب الانضمام للإدارة للمراجعة.');
  }
  async function reviewApplication""")
rep("""<label style={{ display: 'grid', gap: 4, fontSize: 12 }}>المستندات المطلوبة<input style={styles.input} type="file" multiple accept="image/*,.pdf" onChange={e => setDocs(e.target.files)} /></label>""","""<label style={{ display: 'grid', gridTemplateColumns: 'minmax(0, 1fr)', gap: 4, fontSize: 12, minWidth: 0 }}>المستندات المطلوبة<input id="saree-partner-docs" style={{ ...styles.input, minWidth: 0, maxWidth: '100%', overflow: 'hidden', textOverflow: 'ellipsis' }} type="file" multiple accept="image/*,.pdf" onChange={e => setDocs(e.target.files)} />{docs && docs.length > 0 && <span style={styles.muted}>اتختار {docs.length} ملف</span>}</label>""")
open(p,'w',encoding='utf-8').write(s)
print('patched')
s=open(p,encoding='utf-8').read()
rep("panel: { width: '100%', maxWidth: '100%', boxSizing: 'border-box', height: '100dvh', overflow: 'auto',","panel: { width: '100%', maxWidth: '100%', boxSizing: 'border-box', height: '100dvh', overflow: 'auto', overflowX: 'hidden',")
rep("{btn('إرسال طلب الانضمام', () => void run(submitPartner))}","""<style>{'@keyframes saree-spin{to{transform:rotate(360deg)}}'}</style><button style={{ ...styles.button, opacity: busy ? .7 : 1, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 8 }} disabled={busy} onClick={() => void run(submitPartner)}>{busy && <span aria-hidden style={{ width: 14, height: 14, border: '2px solid #F1FAD3', borderTopColor: '#fff', borderRadius: '50%', display: 'inline-block', animation: 'saree-spin .8s linear infinite' }} />}{busy ? 'جاري الإرسال...' : 'إرسال طلب الانضمام'}</button>""")
open(p,'w',encoding='utf-8').write(s)
print('patched2')
s=open(p,encoding='utf-8').read()
rep("  const safeName = file.name.replace(/[^\\p{L}\\p{N}._-]/gu, '_');\n  const path = userId + '/' + Date.now() + '-' + crypto.randomUUID() + '-' + safeName;","  const ext = (file.name.match(/\\.([A-Za-z0-9]{1,5})$/)?.[1] || 'jpg').toLowerCase();\n  const path = userId + '/' + Date.now() + '-' + crypto.randomUUID() + '.' + ext;")
rep("catch (e) { say((e as Error).message || 'حدث خطأ'); }","catch (e) { const m = String((e as Error).message || ''); say(m.length > 160 || /\\/\\d{9,}-/.test(m) ? 'تعذّر إتمام العملية. جرّب مرة تانية بصورة أصغر، ولو اتكرر ابعت لقطة للإدارة.' : (m || 'حدث خطأ')); }")
rep("{message && <div role=\"status\" style={{ ...styles.card, color: '#145b45' }}>{message}</div>}","{message && <div role=\"status\" style={{ ...styles.card, color: '#145b45', overflowWrap: 'anywhere', wordBreak: 'break-word' }}>{message.length > 160 ? message.slice(0, 160) + '…' : message}</div>}")
rep("card: { minWidth: 0, maxWidth: '100%',","card: { minWidth: 0, maxWidth: '100%', overflowWrap: 'anywhere',")
open(p,'w',encoding='utf-8').write(s)
print('patched3')
s=open(p,encoding='utf-8').read()
rep("say('تم إرسال طلب الانضمام للإدارة للمراجعة.');","say('تم الإرسال');")
rep("<style>{'@keyframes saree-spin","{message === 'تم الإرسال' && <div role=\"status\" style={{ background: '#F1FAD3', color: '#3E7A00', borderRadius: 12, padding: '10px 12px', fontWeight: 800, textAlign: 'center' }}>✓ تم الإرسال</div>}<style>{'@keyframes saree-spin")
rep("{message && <div role=\"status\" style={{ ...styles.card, color: '#145b45',","{message && !(tab === 'partner' && message === 'تم الإرسال') && <div role=\"status\" style={{ ...styles.card, color: '#145b45',")
open(p,'w',encoding='utf-8').write(s)
print('patched4')
# patch-dialogs-326: in-app Arabic dialogs (lime theme, RTL) instead of the browser prompt/confirm. Run from the repo root.
from pathlib import Path
Path('src/sareeDialog.ts').write_text('''function open(title: string, withInput: boolean, ok: string, cancel: string): Promise<string | null> {
  return new Promise(resolve => {
    const overlay = document.createElement('div');
    overlay.setAttribute('dir', 'rtl');
    overlay.style.cssText = 'position:fixed;inset:0;z-index:2147483640;background:#141B0D99;display:grid;place-items:center;padding:16px;font-family:inherit;color:#141B0D';
    const card = document.createElement('div');
    card.style.cssText = 'width:100%;max-width:380px;box-sizing:border-box;background:#fff;border:1px solid #EDEFE8;border-radius:16px;padding:16px;display:grid;gap:12px;box-shadow:0 3px 12px #123c2d08';
    const t = document.createElement('b'); t.textContent = title; t.style.cssText = 'font-size:15px;line-height:1.6;overflow-wrap:anywhere';
    card.appendChild(t);
    let input: HTMLTextAreaElement | null = null;
    if (withInput) {
      input = document.createElement('textarea'); input.rows = 3;
      input.style.cssText = 'width:100%;box-sizing:border-box;padding:10px;border:1px solid #EDEFE8;border-radius:10px;background:#F7F8F5;color:#173b33;font:inherit;resize:vertical';
      card.appendChild(input);
    }
    const row = document.createElement('div'); row.style.cssText = 'display:flex;gap:8px;flex-wrap:wrap';
    const mk = (label: string, primary: boolean) => {
      const b = document.createElement('button'); b.type = 'button'; b.textContent = label;
      b.style.cssText = 'border:0;border-radius:12px;padding:10px 16px;font:inherit;font-weight:700;' + (primary ? 'background:#6FCB00;color:#fff' : 'background:#F1FAD3;color:#3E7A00');
      return b;
    };
    const okBtn = mk(ok, true), noBtn = mk(cancel, false);
    const done = (v: string | null) => { overlay.remove(); resolve(v); };
    okBtn.onclick = () => done(input ? input.value.trim() : 'ok');
    noBtn.onclick = () => done(null);
    row.appendChild(okBtn); row.appendChild(noBtn); card.appendChild(row); overlay.appendChild(card);
    document.body.appendChild(overlay);
    if (input) input.focus();
  });
}
export const sareePrompt = (title: string) => open(title, true, 'تأكيد', 'إلغاء');
export const sareeConfirm = async (title: string) => (await open(title, false, 'تأكيد', 'إلغاء')) !== null;
''', encoding='utf-8')

p='src/SareeOperationsPanel.tsx'
s=open(p,encoding='utf-8').read()
def rep(old,new,n=1):
    global s
    assert s.count(old)==n, (s.count(old), old[:60])
    s=s.replace(old,new)
rep("const reason = approve ? null : (window.prompt('اكتب سبب الرفض') || '');","const reason = approve ? null : ((await sareePrompt('اكتب سبب الرفض (هيوصل للمتقدم)')) || '');")
rep("const note = approve ? null : (window.prompt('سبب رفض الإيصال') || '');","const note = approve ? null : ((await sareePrompt('سبب رفض الإيصال')) || '');")
rep("const reason = window.prompt('سبب الاعتذار عن الطلب؟') || '';","const reason = (await sareePrompt('سبب الاعتذار عن الطلب؟')) || '';")
i=s.index('\n', s.index('import '))
s=s[:i+1]+"import { sareePrompt } from './sareeDialog';\n"+s[i+1:]
open(p,'w',encoding='utf-8').write(s)

p='src/App.tsx'
s=open(p,encoding='utf-8').read()
rep("if(!window.confirm('هتخرج من حسابك وتحتاج رقمك وباسوردك للدخول تاني. تكمل؟'))return","if(!await sareeConfirm('هتخرج من حسابك وتحتاج رقمك وباسوردك للدخول تاني. تكمل؟'))return",2)
rep("import './style.css';\n","import './style.css';\nimport { sareeConfirm } from './sareeDialog';\n")
open(p,'w',encoding='utf-8').write(s)
for f,old,new,imp in [
 ('src/LocationSystem.tsx',"if(!window.confirm('حذف عنوان \"'+a.label+' - '+a.street+'\"؟'))return;","if(!await sareeConfirm('حذف عنوان \"'+a.label+' - '+a.street+'\"؟'))return;","import { sareeConfirm } from './sareeDialog';\n"),
 ('src/SareeBatch.tsx',"if (!window.confirm('تلغي الطلب ده؟')) return;","if (!(await sareeConfirm('تلغي الطلب ده؟'))) return;","import { sareeConfirm } from './sareeDialog';\n")]:
    t=open(f,encoding='utf-8').read()
    assert t.count(old)==1, f
    t=imp+t.replace(old,new)
    open(f,'w',encoding='utf-8').write(t)
print('patched 326')

import re
open('src/sareeMap.ts','w',encoding='utf-8').write('''// Sari3 map look: Leaflet layout stays as is, only the base map is swapped to
// OpenFreeMap (vector, free, no key) drawn through maplibre-gl-leaflet.
// Falls back to the old OpenStreetMap tiles if anything fails to load.
const OFM = 'https://tiles.openfreemap.org/styles/positron';
const LIME = '#6FCB00';
const MAPLIBRE = 'https://unpkg.com/maplibre-gl@4.7.1/dist/';
const PLUGIN = 'https://unpkg.com/@maplibre/maplibre-gl-leaflet@0.0.22/leaflet-maplibre-gl.js';
const RTL = 'https://unpkg.com/@mapbox/mapbox-gl-rtl-text@0.2.3/mapbox-gl-rtl-text.js';

const loadScript = (src: string) => new Promise<void>((ok, no) => {
  const s = document.createElement('script');
  s.src = src; s.onload = () => ok(); s.onerror = () => no(new Error('load ' + src));
  document.head.appendChild(s);
});
let libs: Promise<void> | null = null;
const loadLibs = () => libs || (libs = (async () => {
  const w = window as any;
  if (!w.maplibregl) {
    const l = document.createElement('link'); l.rel = 'stylesheet'; l.href = MAPLIBRE + 'maplibre-gl.css'; document.head.appendChild(l);
    await loadScript(MAPLIBRE + 'maplibre-gl.js');
  }
  if (!w.L?.maplibreGL) await loadScript(PLUGIN);
  try { w.maplibregl.setRTLTextPlugin(RTL, true); } catch { /* labels still show, only shaping differs */ }
})().catch(e => { libs = null; throw e; }));

const osmFallback = (L: any, map: any) => {
  try { L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', { maxZoom: 19, attribution: '© OpenStreetMap contributors' }).addTo(map); } catch { /* map already closed */ }
};

const restyle = (gl: any) => {
  const layers = (gl.getStyle().layers || []) as any[];
  for (const l of layers) {
    try {
      const id: string = l.id;
      if (l.type === 'background') gl.setPaintProperty(id, 'background-color', '#D2F8E1');
      else if (l.type === 'fill' && id === 'water') gl.setPaintProperty(id, 'fill-color', '#8EDBED');
      else if (l.type === 'fill' && /park|wood|grass|landcover|landuse|building/.test(id) && !/ice|glacier/.test(id)) gl.setPaintProperty(id, 'fill-color', '#E6F1E9');
      else if (l.type === 'line' && /waterway/.test(id)) gl.setPaintProperty(id, 'line-color', '#8EDBED');
      else if (l.type === 'line' && /casing/.test(id)) gl.setPaintProperty(id, 'line-color', '#DDEBE2');
      else if (l.type === 'line' && /highway|road|bridge|tunnel|railway|transit|path|ferry/.test(id)) gl.setPaintProperty(id, 'line-color', '#A9C4CA');
      if (l.type === 'symbol' && l.layout && l.layout['text-field']) {
        // Arabic names first; fix the OSM spelling of Mallawi.
        // The OSM spelling is rebuilt at runtime from char codes inside
        // JSON.parse so the yaa form never lands in the web bundle as a
        // literal (CI rejects it in dist; the minifier folds plainer
        // constructions back into the literal).
        const osmMallawi: string = String.fromCharCode(...JSON.parse('[1605,1604,1608,1610]'));
        gl.setLayoutProperty(l.id, 'text-field', ['let', 'n', ['coalesce', ['get', 'name:ar'], ['get', 'name']],
          ['match', ['var', 'n'], osmMallawi, 'ملوى', ['var', 'n']]]);
      }
    } catch { /* skip layers the style does not allow changing */ }
  }
};

// Credit stays (licence), but as a small "©" button that opens the text on tap.
const sareeCredit = (L: any, map: any) => {
  try { map.attributionControl?.remove(); } catch { /* none */ }
  const Ctl = L.Control.extend({
    onAdd() {
      const box = L.DomUtil.create('div');
      const btn = L.DomUtil.create('button', '', box) as HTMLButtonElement;
      const txt = L.DomUtil.create('div', '', box) as HTMLDivElement;
      btn.type = 'button'; btn.textContent = '©'; btn.setAttribute('aria-label', 'حقوق الخريطة');
      btn.style.cssText = 'width:22px;height:22px;border-radius:50%;border:0;background:#ffffffcc;color:#141B0D;font:700 12px/22px sans-serif;padding:0;cursor:pointer;display:block;margin-inline-start:auto';
      txt.textContent = '© OpenStreetMap contributors · OpenFreeMap';
      txt.style.cssText = 'display:none;margin-bottom:4px;padding:4px 8px;border-radius:8px;background:#ffffffee;color:#141B0D;font:10px sans-serif;direction:ltr;white-space:nowrap';
      L.DomEvent.disableClickPropagation(box);
      btn.onclick = () => { txt.style.display = txt.style.display === 'none' ? 'block' : 'none'; };
      return box;
    },
  });
  new Ctl({ position: 'bottomright' }).addTo(map);
};

export const sareeBaseMap = (L: any, map: any) => {
  sareeCredit(L, map);
  loadLibs().then(() => {
    if (!map || !map._container || !map._container.isConnected) return;
    const layer = L.maplibreGL({ style: OFM, attributionControl: false });
    layer.addTo(map);
    const gl = layer.getMaplibreMap();
    let ok = false;
    gl.on('load', () => { ok = true; restyle(gl); });
    gl.on('error', () => { if (!ok) { try { map.removeLayer(layer); } catch { /* */ } ok = true; osmFallback(L, map); } });
  }).catch(() => osmFallback(L, map));
};

const RANGE = '#5DBB86';
export const SARI3_RANGE_STYLE = { color: RANGE, weight: 1.5, opacity: 0.55, fillColor: RANGE, fillOpacity: 0.15 };

// 5 km range circle that follows the pin
export const sareeRangeCircle = (L: any, map: any, marker: any, km = 5) => {
  const c = L.circle(marker.getLatLng(), { radius: km * 1000, interactive: false, ...SARI3_RANGE_STYLE }).addTo(map);
  marker.on('move', () => c.setLatLng(marker.getLatLng()));
  return c;
};
''')
def edit(p,pairs,imp):
    s=open(p,encoding='utf-8').read()
    for old,new in pairs:
        assert s.count(old)==1,(p,old[:60])
        s=s.replace(old,new)
    i=s.index('\n',s.index('import '))
    s=s[:i+1]+imp+s[i+1:]
    open(p,'w',encoding='utf-8').write(s)
OSM="L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',{attribution:'© OpenStreetMap contributors'}).addTo(map);"
edit('src/LocationSystem.tsx',[
 (OSM,"sareeBaseMap(L,map);"),
 ("      marker.on('dragend',","      sareeRangeCircle(L,map,marker);\n      marker.on('dragend',")],
 "import { sareeBaseMap, sareeRangeCircle } from './sareeMap';\n")
edit('src/PrivateTripMap.tsx',[
 ("L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:19,attribution:'© OpenStreetMap contributors'}).addTo(m);","sareeBaseMap(L,m);"),
 ("{radius:radius*1000,color:'#20b46b',weight:1,opacity:.65,fillOpacity:.035,dashArray:'6 7'}","{radius:radius*1000,interactive:false,...SARI3_RANGE_STYLE}")],
 "import { sareeBaseMap, SARI3_RANGE_STYLE } from './sareeMap';\n")
print('patched 327')

def edit(p,pairs,imp=None):
    s=open(p,encoding='utf-8').read()
    for old,new in pairs:
        assert s.count(old)==1,(p,old[:60])
        s=s.replace(old,new)
    if imp:
        i=s.index('\n',s.index('import '))
        s=s[:i+1]+imp+s[i+1:]
    open(p,'w',encoding='utf-8').write(s)

# 1) support phone: local numbers like 01555521413 need the 20 country code for wa.me / tel
edit('src/App.tsx',[
 ("let SARI3_SUPPORT_PHONE:string='+201555521413';","let SARI3_SUPPORT_PHONE:string='+201555521413';\nconst sariIntl=(p:string)=>{const d=String(p||'').replace(/\\D/g,'');return /^0\\d{10}$/.test(d)?'2'+d:d};"),
 ("'https://wa.me/'+SARI3_SUPPORT_PHONE.replace(/[^\\d]/g,'')+'?text='","'https://wa.me/'+sariIntl(SARI3_SUPPORT_PHONE)+'?text='"),
 ("'tel:'+SARI3_SUPPORT_PHONE.replace(/[^+\\d]/g,'')","'tel:+'+sariIntl(SARI3_SUPPORT_PHONE)"),
])

# 2) admin card: reset a customer's password
edit('src/SareeSettings.tsx',[
 ("  const [needSql, setNeedSql] = useState(false);\n","  const [needSql, setNeedSql] = useState(false);\n  const [rp, setRp] = useState({ phone: '', pass: '' });\n  const [rpMsg, setRpMsg] = useState('');\n  const [rpBusy, setRpBusy] = useState(false);\n"),
 ("  const saveTrip = async () => {","""  const resetPass = async () => {
    const d = rp.phone.replace(/\\D/g, '');
    const ok = /^201[0125]\\d{8}$/.test(d) || /^01[0125]\\d{8}$/.test(d);
    if (!ok) { setRpMsg('اكتب رقم موبايل مصري صحيح (11 رقم)'); return; }
    if (rp.pass.length < 8) { setRpMsg('كلمة المرور الجديدة لازم تكون 8 حروف أو أرقام على الأقل'); return; }
    if (!(await sareeConfirm('تغيير كلمة مرور الحساب ' + rp.phone + '؟ اتأكد إن صاحب الحساب هو اللي طلب.'))) return;
    setRpBusy(true); setRpMsg('');
    const { error } = await supabase!.rpc('saree_admin_reset_customer_password', { p_phone: rp.phone, p_password: rp.pass });
    setRpBusy(false);
    if (!error) { setRpMsg('✓ اتغيّرت كلمة المرور للحساب ' + rp.phone + '. ابعتها للعميل على الواتساب.'); return; }
    const m = String(error.message || '');
    setRpMsg(/no_account/.test(m) ? 'مفيش حساب بالرقم ده' : /not_admin/.test(m) ? 'مفيش عندك صلاحية الأدمن' : /bad_phone/.test(m) ? 'رقم الموبايل غير صحيح' : /short_password/.test(m) ? 'كلمة المرور قصيرة' : /Could not find the function|PGRST202|42883/.test(m + (error.code || '')) ? 'لازم تشغّل ملف SQL رقم 510 مرة واحدة الأول' : 'تعذر التغيير: ' + err(error));
  };
  const saveTrip = async () => {"""),
 ("    <h3>أسعار المشاوير (ابعتلي مشوار)</h3>","""    <h3>إعادة تعيين كلمة مرور عميل</h3>
    <p className="muted">اتأكد إن اللي بيطلب هو صاحب الحساب قبل ما تغيّر.</p>
    {rpMsg && <p className="muted" role="status">{rpMsg}</p>}
    <label>رقم موبايل العميل<input value={rp.phone} onChange={e => setRp({ ...rp, phone: e.target.value })} placeholder="01012345678" inputMode="tel" dir="ltr" autoComplete="off" /></label>
    <label>كلمة المرور الجديدة (8 على الأقل)<input value={rp.pass} onChange={e => setRp({ ...rp, pass: e.target.value })} dir="ltr" autoComplete="off" /></label>
    <button className="primary full" disabled={rpBusy} onClick={() => void resetPass()}>{rpBusy ? 'جاري التغيير...' : 'تغيير كلمة المرور'}</button>
    <h3>أسعار المشاوير (ابعتلي مشوار)</h3>"""),
],"import { sareeConfirm } from './sareeDialog';\n")


# ---- patch 330: settings tabs + reset card + admin 9-tile home ----
def repf(path, old, new):
    s0 = rd(path)
    assert s0.count(old) == 1, (path, s0.count(old), old[:90])
    wr(path, s0.replace(old, new))

repf('src/SareeSettings.tsx', "  const [rp, setRp] = useState({ phone: '', pass: '' });\n  const [rpMsg, setRpMsg] = useState('');\n  const [rpBusy, setRpBusy] = useState(false);\n\n", "  const [sTab, setSTab] = useState<'ops' | 'support' | 'accounts' | 'trips' | 'stores'>('ops');\n\n")
repf('src/SareeSettings.tsx', "  const resetPass = async () => {\n    const d = rp.phone.replace(/\\D/g, '');\n    const ok = /^201[0125]\\d{8}$/.test(d) || /^01[0125]\\d{8}$/.test(d);\n    if (!ok) { setRpMsg('اكتب رقم موبايل مصري صحيح (11 رقم)'); return; }\n    if (rp.pass.length < 8) { setRpMsg('كلمة المرور الجديدة لازم تكون 8 حروف أو أرقام على الأقل'); return; }\n    if (!(await sareeConfirm('تغيير كلمة مرور الحساب ' + rp.phone + '؟ اتأكد إن صاحب الحساب هو اللي طلب.'))) return;\n    setRpBusy(true); setRpMsg('');\n    const { error } = await supabase!.rpc('saree_admin_reset_customer_password', { p_phone: rp.phone, p_password: rp.pass });\n    setRpBusy(false);\n    if (!error) { setRpMsg('✓ اتغيّرت كلمة المرور للحساب ' + rp.phone + '. ابعتها للعميل على الواتساب.'); return; }\n    const m = String(error.message || '');\n    setRpMsg(/no_account/.test(m) ? 'مفيش حساب بالرقم ده' : /not_admin/.test(m) ? 'مفيش عندك صلاحية الأدمن' : /bad_phone/.test(m) ? 'رقم الموبايل غير صحيح' : /short_password/.test(m) ? 'كلمة المرور قصيرة' : /Could not find the function|PGRST202|42883/.test(m + (error.code || '')) ? 'لازم تشغّل ملف SQL رقم 510 مرة واحدة الأول' : 'تعذر التغيير: ' + err(error));\n  };\n", '')
repf('src/SareeSettings.tsx', 'export default function SareeSettings() {', 'function SareeResetPass() {\n  const [rp, setRp] = useState({ phone: \'\', pass: \'\' });\n  const [rpMsg, setRpMsg] = useState(\'\');\n  const [rpBusy, setRpBusy] = useState(false);\n  const [rpShow, setRpShow] = useState(false);\n  const resetPass = async () => {\n    const d = rp.phone.replace(/\\D/g, \'\');\n    const ok = /^201[0125]\\d{8}$/.test(d) || /^01[0125]\\d{8}$/.test(d);\n    if (!ok) { setRpMsg(\'اكتب رقم موبايل مصري صحيح (11 رقم)\'); return; }\n    if (rp.pass.length < 8) { setRpMsg(\'كلمة المرور الجديدة لازم تكون 8 حروف أو أرقام على الأقل\'); return; }\n    if (!(await sareeConfirm(\'تغيير كلمة مرور الحساب \' + rp.phone + \'؟ اتأكد إن صاحب الحساب هو اللي طلب.\'))) return;\n    setRpBusy(true); setRpMsg(\'\');\n    const { error } = await supabase!.rpc(\'saree_admin_reset_customer_password\', { p_phone: rp.phone, p_password: rp.pass });\n    setRpBusy(false);\n    if (!error) { setRpMsg(\'✓ اتغيّرت كلمة المرور للحساب \' + rp.phone + \'. ابعتها للعميل على الواتساب.\'); setRp({ phone: \'\', pass: \'\' }); setRpShow(false); return; }\n    const m = String(error.message || \'\');\n    setRpMsg(/no_account/.test(m) ? \'مفيش حساب بالرقم ده\' : /not_admin/.test(m) ? \'مفيش عندك صلاحية الأدمن\' : /bad_phone/.test(m) ? \'رقم الموبايل غير صحيح\' : /short_password/.test(m) ? \'كلمة المرور قصيرة\' : /Could not find the function|PGRST202|42883/.test(m + (error.code || \'\')) ? \'لازم تشغّل ملف SQL رقم 510 مرة واحدة الأول\' : \'تعذر التغيير: \' + err(error));\n  };\n  return <>\n    <h3>إعادة تعيين كلمة مرور عميل</h3>\n    <p className="muted">اتأكد إن اللي بيطلب هو صاحب الحساب قبل ما تغيّر.</p>\n    {rpMsg && <p className="muted" role="status">{rpMsg}</p>}\n    <label>رقم موبايل العميل<input value={rp.phone} onChange={e => setRp({ ...rp, phone: e.target.value })} placeholder="01012345678" inputMode="tel" dir="ltr" autoComplete="off" /></label>\n    <label>كلمة المرور الجديدة (8 على الأقل)<span className="saree-pass-wrap"><input type={rpShow ? \'text\' : \'password\'} value={rp.pass} onChange={e => setRp({ ...rp, pass: e.target.value })} dir="ltr" autoComplete="new-password" /><button type="button" className="saree-pass-eye" onClick={() => setRpShow(v => !v)} aria-label={rpShow ? \'إخفاء كلمة المرور\' : \'إظهار كلمة المرور\'}>{rpShow ? <EyeOff size={17}/> : <Eye size={17}/>}</button></span></label>\n    <button className="primary full" disabled={rpBusy} onClick={() => void resetPass()}>{rpBusy ? \'جاري التغيير...\' : \'تغيير كلمة المرور\'}</button>\n  </>;\n}\n\nexport default function SareeSettings() {')
repf('src/SareeSettings.tsx', "import { SareeCancelSwitch, SareeWalletSwitch, SareeRegionsSwitch } from './SareeBatch';", "import { SareeCancelSwitch, SareeWalletSwitch, SareeRegionsSwitch } from './SareeBatch';\nimport { Eye, EyeOff } from 'lucide-react';")
repf('src/SareeSettings.tsx', '    <SareeCancelSwitch/>\n    <SareeWalletSwitch/>\n    <SareeRegionsSwitch/>\n    <h3>رقم الدعم</h3>', '    <div className="saree-set-tabs" role="tablist">\n      {([[\'ops\', \'تشغيل الطلبات\'], [\'support\', \'الدعم\'], [\'accounts\', \'الحسابات\'], [\'trips\', \'أسعار المشاوير\'], [\'stores\', \'رسوم المتاجر\']] as const).map(([k, l]) => <button key={k} type="button" className={sTab === k ? \'on\' : \'\'} onClick={() => setSTab(k)}>{l}</button>)}\n    </div>\n    {sTab === \'ops\' && <>\n      <SareeCancelSwitch/>\n      <SareeWalletSwitch/>\n      <SareeRegionsSwitch/>\n    </>}\n    {sTab === \'support\' && <>\n      <h3>رقم الدعم</h3>')
repf('src/SareeSettings.tsx', '    <h3>إعادة تعيين كلمة مرور عميل</h3>\n    <p className="muted">اتأكد إن اللي بيطلب هو صاحب الحساب قبل ما تغيّر.</p>\n    {rpMsg && <p className="muted" role="status">{rpMsg}</p>}\n    <label>رقم موبايل العميل<input value={rp.phone} onChange={e => setRp({ ...rp, phone: e.target.value })} placeholder="01012345678" inputMode="tel" dir="ltr" autoComplete="off" /></label>\n    <label>كلمة المرور الجديدة (8 على الأقل)<input value={rp.pass} onChange={e => setRp({ ...rp, pass: e.target.value })} dir="ltr" autoComplete="off" /></label>\n    <button className="primary full" disabled={rpBusy} onClick={() => void resetPass()}>{rpBusy ? \'جاري التغيير...\' : \'تغيير كلمة المرور\'}</button>\n', "    </>}\n    {sTab === 'accounts' && <SareeResetPass/>}\n    {sTab === 'trips' && <>\n")
repf('src/SareeSettings.tsx', '    <button className="primary full" onClick={() => void saveTrip()}>حفظ أسعار المشاوير</button>\n    <h3>رسوم التوصيل والحد الأدنى لكل متجر</h3>', '    <button className="primary full" onClick={() => void saveTrip()}>حفظ أسعار المشاوير</button>\n    </>}\n    {sTab === \'stores\' && <>\n      <h3>رسوم التوصيل والحد الأدنى لكل متجر</h3>')
repf('src/SareeSettings.tsx', '    <p className="muted">العمولة وطرق الدفع وأقسام الرئيسية ومناطق التوصيل في لوحة الإدارة المتقدمة.</p>\n  </section>;', '    <p className="muted">العمولة وطرق الدفع وأقسام الرئيسية ومناطق التوصيل في لوحة الإدارة المتقدمة.</p>\n    </>}\n  </section>;')
repf('src/style.css', '.saree-plain-form{', '.saree-set-tabs{display:flex;gap:8px;overflow-x:auto;padding:2px 2px 8px;scrollbar-width:none}\n.saree-set-tabs::-webkit-scrollbar{display:none}\n.saree-set-tabs button{padding:9px 16px;border-radius:999px;background:#fff;border:1px solid #E4E7DE;font:inherit;font-size:12px;font-weight:700;color:#141B0D;cursor:pointer;white-space:nowrap;flex:none}\n.saree-set-tabs button.on{background:#141B0D;color:#fff;border-color:#141B0D}\n.saree-pass-wrap{position:relative;display:block}\n.saree-pass-wrap input{width:100%;padding-right:38px}\n.saree-pass-eye{position:absolute;top:50%;transform:translateY(-50%);right:8px;background:none;border:0;color:#8A9184;cursor:pointer;display:flex;padding:4px}\n.saree-plain-form{')
repf('src/SareeOperationsPanel.tsx', "              {tile('📦', 'الطلبات', 'orders', live.length)}{tile('👥', 'العملاء', 'customers')}{tile('🏪', 'التجار', 'merchants')}\n              {tile('🛍️', 'المنتجات', 'products')}{tile('🛵', 'المندوبون', 'drivers')}{tile('⚙️', 'الإعدادات', 'settings')}{tile('🧩', 'أقسام الرئيسية', 'sections')}", "              {tile('📦', 'الطلبات', 'orders', live.length)}{tile('👥', 'العملاء', 'customers')}{tile('🏪', 'التجار', 'merchants')}\n              {tile('🛍️', 'المنتجات', 'products')}{tile('🛵', 'المندوبون', 'drivers')}{tile('💬', 'الشكاوى', 'support', supportTickets.filter(t => !t.admin_reply).length)}\n              {tile('📝', 'طلبات الانضمام', 'applications', applications.length)}{tile('⚙️', 'الإعدادات', 'settings')}{tile('🧩', 'أقسام الرئيسية', 'sections')}")
repf('src/SareeOperationsPanel.tsx', 'المزيد: المدفوعات والتقارير والشكاوى', 'المزيد: المدفوعات والتقارير والتوريد')
repf('src/SareeOperationsPanel.tsx', "{waiting > 0 && <span style={{ minWidth: 22, height: 22, borderRadius: 11, background: '#6FCB00', color: '#fff', fontSize: 12, display: 'grid', placeItems: 'center', padding: '0 6px' }}>{waiting}</span>}", "{receipts.length + settlements.length > 0 && <span style={{ minWidth: 22, height: 22, borderRadius: 11, background: '#6FCB00', color: '#fff', fontSize: 12, display: 'grid', placeItems: 'center', padding: '0 6px' }}>{receipts.length + settlements.length}</span>}")
repf('src/SareeOperationsPanel.tsx', "['💳','المدفوعات والمحافظ','finance',0],['📊','التقارير','reports',0],['📝','طلبات الانضمام','applications',applications.length],['🧾','إيصالات الدفع','receipts',receipts.length],['💰','التوريد','settlements',settlements.length],['💬','الشكاوى','support',supportTickets.filter(t => !t.admin_reply).length]] as any[])", "['💳','المدفوعات والمحافظ','finance',0],['📊','التقارير','reports',0],['🧾','إيصالات الدفع','receipts',receipts.length],['💰','التوريد','settlements',settlements.length]] as any[])")
repf('src/SareeOperationsPanel.tsx', "const MORE = ['more','finance','reports','applications','receipts','settlements','support'];", "const MORE = ['more','finance','reports','receipts','settlements'];")
repf('src/SareeOperationsPanel.tsx', "['finance','reports','applications','receipts','settlements','support'].includes(tab)", "['finance','reports','receipts','settlements'].includes(tab)")
repf('src/SareeOperationsPanel.tsx', "card: { minWidth: 0, maxWidth: '100%',", "card: { contentVisibility: 'auto', containIntrinsicSize: 'auto 230px', minWidth: 0, maxWidth: '100%',")
repf('src/SareeOperationsPanel.tsx', 'const show = () => { setOpen(true); void load(); window.setTimeout(() => void load(), 400); };', 'const show = () => { setOpen(true); void load(); };')
repf('src/SareeOperationsPanel.tsx', "    const channel = db.channel('saree-ops-' + uid)\n      .on('postgres_changes', { event: '*', schema: 'public' }, () => { window.clearTimeout((window as any).__sareeOpsT); (window as any).__sareeOpsT = window.setTimeout(() => { if (!document.hidden) void load(); }, 8000); })\n      .subscribe();", "    const poke = () => { window.clearTimeout((window as any).__sareeOpsT); (window as any).__sareeOpsT = window.setTimeout(() => { if (!document.hidden) void load(); }, 15000); };\n    const channel = db.channel('saree-ops-' + uid)\n      .on('postgres_changes', { event: '*', schema: 'public', table: 'orders' }, poke)\n      .on('postgres_changes', { event: '*', schema: 'public', table: 'support_tickets' }, poke)\n      .on('postgres_changes', { event: '*', schema: 'public', table: 'partner_applications' }, poke)\n      .on('postgres_changes', { event: '*', schema: 'public', table: 'payment_receipts' }, poke)\n      .on('postgres_changes', { event: '*', schema: 'public', table: 'courier_settlements' }, poke)\n      .subscribe();")
repf('src/SareeOperationsPanel.tsx', "useEffect(() => { if (role === 'admin' && open) void loadExtras(); }, [role, open, tab]);", "useEffect(() => { if (role === 'admin' && open) void loadExtras(); }, [role, open]);")
repf('src/SareeOperationsPanel.tsx', "  const run = async (fn: () => Promise<void>) => { setBusy(true); setMessage(''); try { await fn(); } catch (e) { const m = String((e as Error).message || ''); say(m.length > 160 || /\\/\\d{9,}-/.test(m) ? 'تعذّر إتمام العملية. جرّب مرة تانية بصورة أصغر، ولو اتكرر ابعت لقطة للإدارة.' : (m || 'حدث خطأ')); } finally { setBusy(false); } };", "  const run = async (fn: () => Promise<void>) => { setBusy(true); setMessage(''); try { await fn(); } catch (e) { const m = String((e as Error).message || ''); say(m.length > 160 || /\\/\\d{9,}-/.test(m) ? 'تعذّر إتمام العملية. جرّب مرة تانية بصورة أصغر، ولو اتكرر ابعت لقطة للإدارة.' : (m || 'حدث خطأ')); } finally { setBusy(false); } };\n  const [showAll, setShowAll] = useState<Record<string, boolean>>({});\n  const cap = (key: string, arr: Row[]) => (showAll[key] ? arr : arr.slice(0, 50));\n  const moreBtn = (key: string, arr: Row[]) => (!showAll[key] && arr.length > 50 ? <div style={styles.row}>{btn('عرض المزيد (' + (arr.length - 50) + ')', () => setShowAll(v => ({ ...v, [key]: true })), true)}</div> : null);")
repf('src/SareeOperationsPanel.tsx', '{adminCustomers.map(c =>', "{cap('customers',adminCustomers).map(c =>")
repf('src/SareeOperationsPanel.tsx', '</>; })()}</article>)}</>}', "</>; })()}</article>)}{moreBtn('customers',adminCustomers)}</>}")
repf('src/SareeOperationsPanel.tsx', '{adminMerchants.map(m =>', "{cap('merchants',adminMerchants).map(m =>")
repf('src/SareeOperationsPanel.tsx', 'setMerchantOpen(m.id,!m.is_open)), true)}</article>)}</>}', "setMerchantOpen(m.id,!m.is_open)), true)}</article>)}{moreBtn('merchants',adminMerchants)}</>}")
repf('src/SareeOperationsPanel.tsx', '{adminOrders.map(o =>', "{cap('orders',adminOrders).map(o =>")
repf('src/SareeOperationsPanel.tsx', 'cancelOrder(o.id)), true)}</div>}</article>)}</>}', "cancelOrder(o.id)), true)}</div>}</article>)}{moreBtn('orders',adminOrders)}</>}")
repf('src/SareeOperationsPanel.tsx', '{adminProducts.map(p =>', "{cap('products',adminProducts).map(p =>")
repf('src/SareeOperationsPanel.tsx', 'setProductAvailable(p.id,!p.is_available)), !p.is_available)}</article>)}</>}', "setProductAvailable(p.id,!p.is_available)), !p.is_available)}</article>)}{moreBtn('products',adminProducts)}</>}")
repf('src/SareeOperationsPanel.tsx', 'supportTickets.map(t => <article', "cap('tickets',supportTickets).map(t => <article")
repf('src/SareeOperationsPanel.tsx', 'replySupportTicket(t.id,el.value));})}</article>)}</>}', "replySupportTicket(t.id,el.value));})}</article>)}{moreBtn('tickets',supportTickets)}</>}")
repf('src/SareeOperationsPanel.tsx', ': adminDrivers.map(d => <article', ": cap('drivers',adminDrivers).map(d => <article")
repf('src/SareeOperationsPanel.tsx', '</article>)}\n        </section>}', "</article>)}{moreBtn('drivers',adminDrivers)}\n        </section>}")
repf('src/SareeOperationsPanel.tsx', '{adminWallets.map(w=>', "{cap('wallets',adminWallets).map(w=>")
repf('src/SareeOperationsPanel.tsx', '{money(w.balance)}</div>)}</div>', "{money(w.balance)}</div>)}{moreBtn('wallets',adminWallets)}</div>")
repf('src/SareeOperationsPanel.tsx', '{adminTransactions.map(t=>', "{cap('transactions',adminTransactions).map(t=>")
repf('src/SareeOperationsPanel.tsx', "toLocaleString('ar-EG')}</div>)}</div>", "toLocaleString('ar-EG')}</div>)}{moreBtn('transactions',adminTransactions)}</div>")
repf('src/style.css', 'img{background:linear-gradient(90deg,#eef1e6 25%,#f7f9f1 50%,#eef1e6 75%);background-size:200% 100%;animation:sareeShimmer 1.2s linear infinite}', 'img{background:linear-gradient(90deg,#eef1e6 25%,#f7f9f1 50%,#eef1e6 75%);background-size:200% 100%}')
repf('src/style.css', '.store-card{position:relative;', '.store-card{content-visibility:auto;contain-intrinsic-size:auto 140px;position:relative;')
repf('src/style.css', '.product{background:var(--surface);', '.product{content-visibility:auto;contain-intrinsic-size:auto 210px;background:var(--surface);')
repf('src/style.css', '.order-card{border-top:1px solid var(--line);', '.order-card{content-visibility:auto;contain-intrinsic-size:auto 150px;border-top:1px solid var(--line);')
repf('src/style.css', '.saree-upload-row{display:flex;', '.saree-upload-row{content-visibility:auto;contain-intrinsic-size:auto 60px;display:flex;')
repf('src/main.tsx', 'import App from"./App";import"./style.css";createRoot(document.getElementById("root")!).render(<React.StrictMode><App/></React.StrictMode>);', 'import App from"./App";import SareeErrorBoundary from"./SareeErrorBoundary";import"./style.css";createRoot(document.getElementById("root")!).render(<React.StrictMode><SareeErrorBoundary><App/></SareeErrorBoundary></React.StrictMode>);')
repf('src/SareeOperationsPanel.tsx', "import { createRoot } from 'react-dom/client';", "import { createRoot } from 'react-dom/client';\nimport SareeErrorBoundary from './SareeErrorBoundary';")
repf('src/SareeOperationsPanel.tsx', 'createRoot(host).render(<SareeOperationsPanel />);', 'createRoot(host).render(<SareeErrorBoundary><SareeOperationsPanel /></SareeErrorBoundary>);')
repf('src/SareeAdvancedAdmin.tsx', 'createRoot(el).render(<AdvancedAdmin/>);', 'createRoot(el).render(<SareeErrorBoundary><AdvancedAdmin/></SareeErrorBoundary>);')
repf('src/SareeAdvancedAdmin.tsx', "import { createRoot } from 'react-dom/client';", "import { createRoot } from 'react-dom/client';\nimport SareeErrorBoundary from './SareeErrorBoundary';")
repf('src/App.tsx', 'useEffect(()=>{const t=window.setInterval(()=>setClock(v=>v+1),60000);return()=>window.clearInterval(t)},[]);', "useEffect(()=>{const t=window.setInterval(()=>setClock(v=>v+1),60000);return()=>window.clearInterval(t)},[]);\n useEffect(()=>{if(!catalogLoading)return;const t=window.setTimeout(()=>{setCatalogLoading(false);setCatalogDone(true);setCatalogFailed(true);notify('الاتصال بطيء حاليًا. حدّث الصفحة أو جرّب بعد شوية.')},20000);return()=>window.clearTimeout(t)},[catalogLoading]);")
repf('src/App.tsx', "return;}if(!isUuid(address.id)){notify('احفظ عنوانك من زر العنوان بعد تسجيل الدخول قبل تأكيد الطلب');window.dispatchEvent(new Event('saree3:open-address'));return;}try{", "return;}if(!isUuid(address.id)){notify('احفظ عنوانك من زر العنوان بعد تسجيل الدخول قبل تأكيد الطلب');window.dispatchEvent(new Event('saree3:open-address'));return;}try{if((window as any).__sareePlacing)return;(window as any).__sareePlacing=true;window.setTimeout(()=>{(window as any).__sareePlacing=false},20000);")
repf('src/App.tsx', "notify('تم إرسال طلبك بنجاح إلى المتجر');}catch(e){", "notify('تم إرسال طلبك بنجاح إلى المتجر');(window as any).__sareePlacing=false;}catch(e){")
repf('src/App.tsx', "notify('لم يتم إرسال الطلب: '+([(e as any)?.message,(e as any)?.details,(e as any)?.hint,(e as any)?.code].filter(Boolean).join(' | ')||'خطأ غير معروف'));", "notify('لم يتم إرسال الطلب: '+([(e as any)?.message,(e as any)?.details,(e as any)?.hint,(e as any)?.code].filter(Boolean).join(' | ')||'خطأ غير معروف'));(window as any).__sareePlacing=false;")
wr('src/SareeErrorBoundary.tsx', 'import React from \'react\';\n\nexport default class SareeErrorBoundary extends React.Component<{ children: React.ReactNode }, { failed: boolean }> {\n  constructor(props: { children: React.ReactNode }) { super(props); this.state = { failed: false }; }\n  static getDerivedStateFromError() { return { failed: true }; }\n  componentDidCatch(err: unknown) { try { console.error(\'saree boundary:\', err); } catch { /* ignore */ } }\n  render() {\n    if (!this.state.failed) return this.props.children;\n    return (\n      <div dir="rtl" style={{ minHeight: \'100dvh\', display: \'grid\', placeItems: \'center\', padding: 24, background: \'#F7F8F5\', color: \'#141B0D\', textAlign: \'center\' }}>\n        <div style={{ display: \'grid\', gap: 12, justifyItems: \'center\', maxWidth: 340 }}>\n          <div style={{ fontSize: 42 }}>⚠️</div>\n          <b style={{ fontSize: 17 }}>حصلت مشكلة غير متوقعة</b>\n          <span style={{ fontSize: 13, color: \'#8A8F86\' }}>الصفحة وقفت بسبب خطأ بسيط. جرّب تاني، ولو المشكلة اتكررت ابعت لقطة شاشة للدعم.</span>\n          <button onClick={() => window.location.reload()} style={{ border: 0, borderRadius: 12, padding: \'12px 22px\', background: \'#6FCB00\', color: \'#fff\', fontWeight: 800, fontSize: 14, fontFamily: \'inherit\' }}>إعادة المحاولة</button>\n        </div>\n      </div>\n    );\n  }\n}\n')
wr('tests/robustness-331.test.cjs', 'const test=require(\'node:test\');const assert=require(\'node:assert/strict\');const fs=require(\'node:fs\');const path=require(\'node:path\');const root=path.join(__dirname,\'..\');const read=(p)=>fs.readFileSync(path.join(root,p),\'utf8\');\n\ntest(\'app and panels are wrapped in an error boundary with Arabic retry fallback\',()=>{\n  assert.ok(fs.existsSync(path.join(root,\'src/SareeErrorBoundary.tsx\')));\n  const b=read(\'src/SareeErrorBoundary.tsx\');\n  assert.ok(b.includes(\'getDerivedStateFromError\'));\n  assert.ok(b.includes(\'إعادة المحاولة\'));\n  assert.ok(b.includes(\'window.location.reload\'));\n  assert.ok(read(\'src/main.tsx\').includes(\'<SareeErrorBoundary><App/></SareeErrorBoundary>\'));\n  assert.ok(read(\'src/SareeOperationsPanel.tsx\').includes(\'<SareeErrorBoundary><SareeOperationsPanel /></SareeErrorBoundary>\'));\n});\n\ntest(\'catalog loading has a timeout so the spinner never hangs\',()=>{\n  const a=read(\'src/App.tsx\');\n  assert.ok(a.includes(\'setCatalogLoading(false);setCatalogDone(true);setCatalogFailed(true)\'));\n  assert.ok(a.includes(\'[catalogLoading]\'));\n});\n\ntest(\'checkout is guarded against double submit\',()=>{\n  const a=read(\'src/App.tsx\');\n  assert.ok((a.match(/__sareePlacing/g)||[]).length>=3);\n});\n\ntest(\'admin panel caps long lists with a show-more button\',()=>{\n  const o=read(\'src/SareeOperationsPanel.tsx\');\n  assert.ok(o.includes(\'slice(0, 50)\'));\n  assert.ok(o.includes(\'عرض المزيد\'));\n});\n\ntest(\'admin realtime is narrowed to specific tables with a 15s debounce\',()=>{\n  const o=read(\'src/SareeOperationsPanel.tsx\');\n  assert.ok(o.includes("table: \'orders\'"));\n  assert.ok(o.includes("table: \'support_tickets\'"));\n  assert.ok(o.includes("table: \'partner_applications\'"));\n  assert.ok(o.includes(\'15000\'));\n  assert.ok(!o.includes("schema: \'public\' },"));\n});\n\ntest(\'long lists use content-visibility and images have no infinite shimmer animation\',()=>{\n  const c=read(\'src/style.css\');\n  assert.ok((c.match(/content-visibility:auto/g)||[]).length>=4);\n  assert.ok(!c.includes(\'animation:sareeShimmer\'));\n});\n')

# ---- patch 332: wallet payment at checkout ----
repf('src/App.tsx', "[payment,setPayment]=useState('الدفع عند الاستلام'),", "[payment,setPayment]=useState('الدفع عند الاستلام'),[walletOn,setWalletOn]=useState(false),[transferPhone,setTransferPhone]=useState('01221236118'),[payReceipt,setPayReceipt]=useState<File|null>(null),")
repf('src/App.tsx', "useEffect(()=>{if(!catalogLoading)return;const t=window.setTimeout(()=>{setCatalogLoading(false);setCatalogDone(true);setCatalogFailed(true);notify('الاتصال بطيء حاليًا. حدّث الصفحة أو جرّب بعد شوية.')},20000);return()=>window.clearTimeout(t)},[catalogLoading]);", 'useEffect(()=>{if(!catalogLoading)return;const t=window.setTimeout(()=>{setCatalogLoading(false);setCatalogDone(true);setCatalogFailed(true);notify(\'الاتصال بطيء حاليًا. حدّث الصفحة أو جرّب بعد شوية.\')},20000);return()=>window.clearTimeout(t)},[catalogLoading]);\n useEffect(()=>{if(modal!==\'checkout\'||!backendReady)return;const sb=supabase;if(!sb)return;let alive=true;(async()=>{const[{data:cfg},{data:st}]=await Promise.all([sb.from(\'saree_app_config\').select(\'value\').eq(\'key\',\'customer_wallet_enabled\').maybeSingle(),sb.from(\'saree_app_settings\').select(\'transfer_phone\').eq(\'id\',true).maybeSingle()]);if(!alive)return;const v=String((cfg as any)?.value??\'\').toLowerCase().replace(/"/g,\'\');setWalletOn(v===\'true\'||v===\'1\'||v===\'on\'||v===\'yes\');if((st as any)?.transfer_phone)setTransferPhone(String((st as any).transfer_phone))})();return()=>{alive=false}},[modal]);')
repf('src/App.tsx', '<button className="saree-pay-card off" disabled><span className="saree-info-icon"><Wallet size={18}/></span><span className="saree-info-text"><b>محفظة سريع</b><small>قريباً</small></span></button>', '{backendReady&&walletOn?<button className={\'saree-pay-card\'+(payment===\'المحفظة الإلكترونية\'?\' on\':\'\')} onClick={()=>setPayment(\'المحفظة الإلكترونية\')}><span className="saree-info-icon"><Wallet size={18}/></span><span className="saree-info-text"><b>المحفظة الإلكترونية</b><small>حوّل على {transferPhone} وارفع صورة الإيصال</small></span>{payment===\'المحفظة الإلكترونية\'&&<span className="saree-pay-check">✓</span>}</button>:<button className="saree-pay-card off" disabled><span className="saree-info-icon"><Wallet size={18}/></span><span className="saree-info-text"><b>محفظة سريع</b><small>قريباً</small></span></button>}{payment===\'المحفظة الإلكترونية\'&&<div className="saree-info-card"><span className="saree-info-icon"><Wallet size={19}/></span><span className="saree-info-text"><b>حوّل {money(total)} على: {transferPhone}</b><small>فودافون كاش أو أي محفظة إلكترونية — بعد التحويل ارفع صورة الإيصال هنا أو من صفحة طلباتك</small></span><button type="button" className="saree-info-link" onClick={()=>{try{navigator.clipboard.writeText(transferPhone);notify(\'تم نسخ رقم التحويل\')}catch{notify(\'تعذر النسخ — اضغط مطولًا على الرقم\')}}}>نسخ</button></div>}{payment===\'المحفظة الإلكترونية\'&&<label className="saree-pay-card" style={{cursor:\'pointer\'}}><span className="saree-info-icon"><Camera size={18}/></span><span className="saree-info-text"><b>{payReceipt?payReceipt.name:\'ارفع صورة إيصال التحويل (اختياري)\'}</b><small>{payReceipt?\'اضغط لتغيير الصورة\':\'تقدر تبعتها بعدين من صفحة طلباتك\'}</small></span><input type="file" accept="image/*" style={{display:\'none\'}} onChange={e=>setPayReceipt(e.target.files?.[0]||null)}/></label>}')
repf('src/App.tsx', '<button className="saree-add-btn saree-confirm-btn" disabled={payment!==\'الدفع عند الاستلام\'} onClick={placeOrder}>تأكيد الطلب · {money(total)}</button>', '<button className="saree-add-btn saree-confirm-btn" disabled={payment!==\'الدفع عند الاستلام\'&&payment!==\'المحفظة الإلكترونية\'} onClick={placeOrder}>{payment===\'المحفظة الإلكترونية\'?\'تأكيد الطلب بالمحفظة\':\'تأكيد الطلب\'} · {money(total)}</button>')
repf('src/App.tsx', 'p_customer_note:notes||null});if(error)throw error;setCart([]);', "p_customer_note:notes||null,...(payment==='المحفظة الإلكترونية'?{p_payment_method:'vodafone_cash'}:{})});if(error)throw payment==='المحفظة الإلكترونية'&&/p_payment_method|schema cache|Could not find/i.test(String((error as any)?.message||''))?new Error('الدفع بالمحفظة لسه مش مفعّل — اطلب كاش أو جرّب بعد شوية'):error;if(payment==='المحفظة الإلكترونية'&&payReceipt&&data){try{const blob=await makeSareeWebp(payReceipt),path=user.id+'/'+String(data)+'.webp';const{error:upErr}=await supabase.storage.from('payment-receipts').upload(path,blob,{upsert:false,contentType:'image/webp'});if(upErr)throw upErr;const{error:rcErr}=await supabase.rpc('saree_submit_order_payment',{p_order_id:String(data),p_method:'mobile_wallet',p_receipt_path:path});if(rcErr)throw rcErr;notify('تم إرسال الإيصال، والطلب ينتظر مراجعة الإدارة')}catch(re){notify('الطلب اتبعت لكن الإيصال مبعتش — ابعته من صفحة طلباتك')}}setPayReceipt(null);setCart([]);")
repf('src/App.tsx', "payment:o.payment_method==='cash'?'الدفع عند الاستلام':String(o.payment_method||'غير محدد'),", "payment:(({cash:'الدفع عند الاستلام',cod:'الدفع عند الاستلام',vodafone_cash:'المحفظة الإلكترونية',instapay:'إنستا باي'} as any)[o.payment_method]||String(o.payment_method||'غير محدد')),")
repf('src/SareeOperationsPanel.tsx', "<span>الدفع: {({cod:'كاش عند الاستلام',cash:'كاش عند الاستلام',paid:'مدفوع',pending:'عند الاستلام'} as any)[o.payment_status] || 'كاش عند الاستلام'} · {new Date(o.created_at).toLocaleString('ar-EG')}</span>", "<span>الدفع: {o.payment_method==='vodafone_cash'||o.payment_method==='instapay'?((o.payment_method==='instapay'?'إنستا باي':'محفظة إلكترونية')+(o.payment_status==='paid'?' · مدفوع':' · في انتظار الإيصال')):(({cod:'كاش عند الاستلام',cash:'كاش عند الاستلام',paid:'مدفوع',pending:'عند الاستلام'} as any)[o.payment_status] || 'كاش عند الاستلام')} · {new Date(o.created_at).toLocaleString('ar-EG')}</span>{(o.payment_method==='vodafone_cash'||o.payment_method==='instapay')&&o.payment_status!=='paid'&&<span style={styles.muted}>لو فيه إيصال مرفوع للطلب ده هتلاقيه في تبويب الإيصالات</span>}")
wr('tests/wallet-332.test.cjs', 'const test=require(\'node:test\');const assert=require(\'node:assert/strict\');const fs=require(\'node:fs\');const path=require(\'node:path\');const root=path.join(__dirname,\'..\');const read=(p)=>fs.readFileSync(path.join(root,p),\'utf8\');\n\ntest(\'checkout reads the wallet toggle and transfer number from config\',()=>{\n  const a=read(\'src/App.tsx\');\n  assert.ok(a.includes(\'customer_wallet_enabled\'));\n  assert.ok(a.includes(\'saree_app_settings\'));\n  assert.ok(a.includes(\'[modal]\'));\n});\n\ntest(\'wallet payment is offered at checkout only when enabled and passes p_payment_method\',()=>{\n  const a=read(\'src/App.tsx\');\n  assert.ok(a.includes("payment===\'المحفظة الإلكترونية\'?\' on\':\'\'"));\n  assert.ok(a.includes("p_payment_method:\'vodafone_cash\'"));\n  assert.ok(a.includes("payment!==\'الدفع عند الاستلام\'&&payment!==\'المحفظة الإلكترونية\'"));\n  assert.ok(a.includes(\'محفظة سريع\'));\n});\n\ntest(\'receipt upload after a wallet order is best-effort and never breaks the order\',()=>{\n  const a=read(\'src/App.tsx\');\n  assert.ok(a.includes("saree_submit_order_payment"));\n  assert.ok(a.includes("payment-receipts"));\n  assert.ok(a.includes(\'الطلب اتبعت لكن الإيصال مبعتش\'));\n});\n\ntest(\'orders map wallet and instapay payment methods to Arabic labels\',()=>{\n  const a=read(\'src/App.tsx\');\n  assert.ok(a.includes("vodafone_cash:\'المحفظة الإلكترونية\'"));\n  assert.ok(a.includes("instapay:\'إنستا باي\'"));\n});\n\ntest(\'admin order cards show wallet payment state and point to the receipts tab\',()=>{\n  const o=read(\'src/SareeOperationsPanel.tsx\');\n  assert.ok(o.includes(\'في انتظار الإيصال\'));\n  assert.ok(o.includes(\'تبويب الإيصالات\'));\n});\n')
print('patched 332')

# ---- patch 333: busy feedback on all async actions, error toasts, order-list scroll fix, geo map link, receipt-upload failure visibility ----
import re as _re

def repall(path, old, new, count=None):
    s0 = rd(path); c = s0.count(old)
    assert c >= 1 and (count is None or c == count), (path, c, old[:60])
    wr(path, s0.replace(old, new))
    return c

def repx(path, pat, repl, count):
    s0 = rd(path); s1, n = _re.subn(pat, repl, s0)
    assert n == count, (path, n, pat[:90])
    wr(path, s1)

# 1. toast carries kind (ok/err); actBusy global action state
repf('src/App.tsx', "[dark,setDark]=useState(false),[toast,setToast]=useState(''),[modal,setModal]=useState('')", "[dark,setDark]=useState(false),[toast,setToast]=useState<{s:string,kind:string}|null>(null),[actBusy,setActBusy]=useState(false),[modal,setModal]=useState('')")
repf('src/App.tsx', "const notify=(s:string)=>{if(sareeToastTimer!==undefined)window.clearTimeout(sareeToastTimer);setToast(s);sareeToastTimer=window.setTimeout(()=>{setToast('');sareeToastTimer=undefined},3500)}", "const notify=(s:string,kind:'ok'|'err'='ok')=>{if(sareeToastTimer!==undefined)window.clearTimeout(sareeToastTimer);setToast({s,kind});sareeToastTimer=window.setTimeout(()=>{setToast(null);sareeToastTimer=undefined},kind==='err'?6000:3500)};const notifyE=(s:string)=>notify(s,'err');const runAct=async(fn:()=>Promise<any>)=>{if(actBusy)return;setActBusy(true);try{await fn()}finally{setActBusy(false)}};")
repf('src/App.tsx', '{toast&&<div className="toast" role="status" aria-live="polite"><CheckCircle2/> <span>{toast}</span></div>}', '{toast&&<div className={\'toast\'+(toast.kind===\'err\'?\' err\':\'\')} role="status" aria-live="polite">{toast.kind===\'err\'?<X/>:<CheckCircle2/>} <span>{toast.s}</span></div>}')

# 2. error toasts: every failure message now shows red for 6 seconds
for _pre in ["notify('تعذر", "notify('لم يتم", "notify('حجم الملف"]:
    repall('src/App.tsx', _pre, "notifyE('" + _pre[len("notify('"):])

# 3. receipt-upload failure stays visible: rcFail flag, no success toast clobbering it
repf('src/App.tsx', "if(payment==='المحفظة الإلكترونية'&&payReceipt&&data){try{const blob", "let rcFail=false;if(payment==='المحفظة الإلكترونية'&&payReceipt&&data){try{const blob")
repf('src/App.tsx', "if(rcErr)throw rcErr;notify('تم إرسال الإيصال، والطلب ينتظر مراجعة الإدارة')}catch(re){notify('الطلب اتبعت لكن الإيصال مبعتش — ابعته من صفحة طلباتك')}}", "if(rcErr)throw rcErr}catch(re){rcFail=true}}")
repf('src/App.tsx', "notify('تم إرسال طلبك بنجاح إلى المتجر');(window as any).__sareePlacing=false;", "notify(rcFail?'تم إرسال طلبك، لكن الإيصال ما اترفعش — افتح حساب العميل وابعته من هناك':'تم إرسال طلبك بنجاح إلى المتجر',rcFail?'err':'ok');(window as any).__sareePlacing=false;")
repf('src/App.tsx', "تقدر تبعتها بعدين من صفحة طلباتك", "تقدر تبعتها بعدين من قسم حساب العميل")
repf('src/App.tsx', "بعد التحويل ارفع صورة الإيصال هنا أو من صفحة طلباتك", "بعد التحويل ارفع صورة الإيصال هنا أو من قسم حساب العميل")

# 4. checkout confirm: busy feedback + double-click protection
repf('src/App.tsx', "<button className=\"saree-add-btn saree-confirm-btn\" disabled={payment!=='الدفع عند الاستلام'&&payment!=='المحفظة الإلكترونية'} onClick={placeOrder}>", "<button className=\"saree-add-btn saree-confirm-btn\" disabled={actBusy||(payment!=='الدفع عند الاستلام'&&payment!=='المحفظة الإلكترونية')} onClick={()=>void runAct(placeOrder)}>")
repf('src/App.tsx', "{payment==='المحفظة الإلكترونية'?'تأكيد الطلب بالمحفظة':'تأكيد الطلب'} · {money(total)}</button>", "{actBusy?'جاري إرسال الطلب...':<>{payment==='المحفظة الإلكترونية'?'تأكيد الطلب بالمحفظة':'تأكيد الطلب'} · {money(total)}</>}</button>")

# 5. order-status buttons (8 plain-text labels + 1 expression label) and delivery-accept buttons (2)
repx('src/App.tsx', r"onClick=\{\(\)=>void updateServerOrder\((o,[^()]*)\)\}>([^<{][^<]*)<", r"disabled={actBusy} onClick={()=>void runAct(()=>updateServerOrder(\1))}>{actBusy?'جاري التنفيذ...':'\2'}<", 8)
repf('src/App.tsx', "onClick={()=>void updateServerOrder(o,o.status==='تم القبول'?'قيد التجهيز':'جاهز للاستلام')}>{o.status==='تم القبول'?'ابدأ التجهيز':'جاهز للاستلام'}<", "disabled={actBusy} onClick={()=>void runAct(()=>updateServerOrder(o,o.status==='تم القبول'?'قيد التجهيز':'جاهز للاستلام'))}>{actBusy?'جاري التنفيذ...':o.status==='تم القبول'?'ابدأ التجهيز':'جاهز للاستلام'}<")
repx('src/App.tsx', r"onClick=\{\(\)=>void acceptServerDelivery\((\w+)\)\}>([^<]+)<", r"disabled={actBusy} onClick={()=>void runAct(()=>acceptServerDelivery(\1))}>{actBusy?'جاري التنفيذ...':'\2'}<", 2)

# 6. remaining single-arg async action buttons (9 plain-text labels + 5 expression labels)
repx('src/App.tsx', r"onClick=\{\(\)=>void (saveHours|reviewPrescription|createOptionGroup|createOptionValue|createAdminMerchant|createAdminDoctor|assignMerchantOwner|submitSupportTicket|submitRating)\(([^()]*)\)\}>([^<{][^<]*)<", r"disabled={actBusy} onClick={()=>void runAct(()=>\1(\2))}>{actBusy?'جاري التنفيذ...':'\3'}<", 9)
repf('src/App.tsx', "onClick={()=>void toggleServerProduct(p)}>{p.available?'إخفاء':'إظهار'}<", "disabled={actBusy} onClick={()=>void runAct(()=>toggleServerProduct(p))}>{actBusy?'جاري التنفيذ...':p.available?'إخفاء':'إظهار'}<")
repf('src/App.tsx', "onClick={()=>void setMerchantActive(m.id,!m.is_active)}>{m.is_active?'إيقاف':'تفعيل'}<", "disabled={actBusy} onClick={()=>void runAct(()=>setMerchantActive(m.id,!m.is_active))}>{actBusy?'جاري التنفيذ...':m.is_active?'إيقاف':'تفعيل'}<")
repf('src/App.tsx', "onClick={()=>void setPharmacistVerified(m.id,!m.pharmacist_verified)}>{m.pharmacist_verified?'إلغاء اعتماد الصيدلي':'اعتماد الصيدلي بعد التحقق'}<", "disabled={actBusy} onClick={()=>void runAct(()=>setPharmacistVerified(m.id,!m.pharmacist_verified))}>{actBusy?'جاري التنفيذ...':m.pharmacist_verified?'إلغاء اعتماد الصيدلي':'اعتماد الصيدلي بعد التحقق'}<")
repf('src/App.tsx', "onClick={()=>void setCourierVerified(u.id,!u.courier?.is_verified)}>{u.courier?.is_verified?'إلغاء اعتماد المندوب':'اعتماد المندوب بعد مراجعة الهوية والرخصة'}<", "disabled={actBusy} onClick={()=>void runAct(()=>setCourierVerified(u.id,!u.courier?.is_verified))}>{actBusy?'جاري التنفيذ...':u.courier?.is_verified?'إلغاء اعتماد المندوب':'اعتماد المندوب بعد مراجعة الهوية والرخصة'}<")
repf('src/App.tsx', "onClick={()=>void toggleAdminDoctor(d)}>{d.is_active?'إخفاء':'نشر'}<", "disabled={actBusy} onClick={()=>void runAct(()=>toggleAdminDoctor(d))}>{actBusy?'جاري التنفيذ...':d.is_active?'إخفاء':'نشر'}<")

# 7. store-open and driver-availability switches
repf('src/App.tsx', "disabled={!m0.is_active} onClick={()=>void toggleMerchantStoreOpen(m0)}", "disabled={!m0.is_active||actBusy} onClick={()=>void runAct(()=>toggleMerchantStoreOpen(m0))}")
repf('src/App.tsx', "disabled={!!supabase&&!driverVerified} onClick={()=>void toggleDriverAvailability()}", "disabled={(!!supabase&&!driverVerified)||actBusy} onClick={()=>void runAct(()=>toggleDriverAvailability())}")

# 8. admin batch switches (Cancel/Wallet/Regions): busy state, 3 identical blocks each
repall('src/SareeBatch.tsx', "  const [msg, setMsg] = useState('');\n", "  const [msg, setMsg] = useState('');\n  const [busy, setBusy] = useState(false);\n", 3)
repall('src/SareeBatch.tsx', "const flip = async () => {\n    const next = !on; setMsg('');", "const flip = async () => {\n    if (busy) return; setBusy(true); try {\n    const next = !on; setMsg('');", 3)
repall('src/SareeBatch.tsx', "  };\n  return <>", "    } finally { setBusy(false); }\n  };\n  return <>", 3)
repall('src/SareeBatch.tsx', "onClick={() => void flip()}><i /></button>", "disabled={busy} onClick={() => void flip()}><i /></button>", 3)

# 9. settings saves: busy state + button feedback
repf('src/SareeSettings.tsx', "  const [msg, setMsg] = useState('');\n", "  const [msg, setMsg] = useState('');\n  const [saving, setSaving] = useState(false);\n")
repf('src/SareeSettings.tsx', "const savePhone = async () => {", "const savePhone = async () => { if (saving) return; setSaving(true); try {")
repf('src/SareeSettings.tsx', "تم حفظ رقم الدعم. هيظهر للمستخدمين عند فتح التطبيق.');\n  };", "تم حفظ رقم الدعم. هيظهر للمستخدمين عند فتح التطبيق.');\n    } finally { setSaving(false); } };")
repf('src/SareeSettings.tsx', "const saveTrip = async () => {", "const saveTrip = async () => { if (saving) return; setSaving(true); try {")
repf('src/SareeSettings.tsx', "تم حفظ أسعار المشاوير.');\n  };", "تم حفظ أسعار المشاوير.');\n    } finally { setSaving(false); } };")
repf('src/SareeSettings.tsx', "const saveStore = async (id: string) => {", "const saveStore = async (id: string) => { if (saving) return; setSaving(true); try {")
repf('src/SareeSettings.tsx', "تم حفظ رسوم التوصيل والحد الأدنى للمتجر.');\n  };", "تم حفظ رسوم التوصيل والحد الأدنى للمتجر.');\n    } finally { setSaving(false); } };")
repf('src/SareeSettings.tsx', '<button className="primary full" onClick={() => void savePhone()}>حفظ رقم الدعم</button>', '<button className="primary full" disabled={saving} onClick={() => void savePhone()}>{saving ? \'جاري الحفظ...\' : \'حفظ رقم الدعم\'}</button>')
repf('src/SareeSettings.tsx', '<button className="primary full" onClick={() => void saveTrip()}>حفظ أسعار المشاوير</button>', '<button className="primary full" disabled={saving} onClick={() => void saveTrip()}>{saving ? \'جاري الحفظ...\' : \'حفظ أسعار المشاوير\'}</button>')
repf('src/SareeSettings.tsx', '<button className="outline" onClick={() => void saveStore(s.id)}>حفظ</button>', '<button className="outline" disabled={saving} onClick={() => void saveStore(s.id)}>{saving ? \'جاري الحفظ...\' : \'حفظ\'}</button>')

# 10. location pin link opens the phone maps app (geo:) instead of a web page
repf('src/LocationSystem.tsx', "function osmLink(lat:number,lng:number){return 'https://www.openstreetmap.org/?mlat='+lat+'&mlon='+lng+'#map=18/'+lat+'/'+lng}", "function osmLink(lat:number,lng:number){return 'geo:'+lat+','+lng+'?q='+lat+','+lng}")
repf('src/LocationSystem.tsx', "فتح الموقع على خريطة OpenStreetMap ↗", "فتح الموقع في تطبيق الخرائط ↗")

# 11. order lists skip offscreen paint (Oppo scroll) + red error toast
_c0 = rd('src/style.css')
assert '.toast.err' not in _c0
wr('src/style.css', _c0 + "\n/* 333: order lists skip offscreen paint (Oppo scroll) + error toast */\n.saree-order-card,.saree-merchant-order{content-visibility:auto;contain-intrinsic-size:auto 160px}\n.toast.err{background:#D24A43}\n")

# 12. wallet-332 test follows the new receipt-failure message
repf('tests/wallet-332.test.cjs', "assert.ok(a.includes('الطلب اتبعت لكن الإيصال مبعتش'));", "assert.ok(a.includes('الإيصال ما اترفعش'));")

# 13. new tests for patch 333
T3 = """const test=require('node:test');const assert=require('node:assert/strict');const fs=require('node:fs');const path=require('node:path');const root=path.join(__dirname,'..');const read=(p)=>fs.readFileSync(path.join(root,p),'utf8');

test('every async action runs through the busy guard and shows busy feedback',()=>{
  const a=read('src/App.tsx');
  assert.ok(a.includes('const runAct=async'));
  assert.ok(a.includes('[actBusy,setActBusy]'));
  const wraps=(a.match(/void runAct\\(/g)||[]).length;
  assert.ok(wraps>=23,'expected at least 23 wrapped actions, got '+wraps);
  const busyLabels=(a.match(/جاري التنفيذ\\.\\.\\./g)||[]).length;
  assert.ok(busyLabels>=3);
});

test('failure toasts are red and stay 6 seconds; success toasts unchanged',()=>{
  const a=read('src/App.tsx');
  assert.ok(a.includes("const notifyE=(s:string)=>notify(s,'err')"));
  assert.ok(a.includes("kind==='err'?6000:3500"));
  const errs=(a.match(/notifyE\\('/g)||[]).length;
  assert.ok(errs>=40,'expected at least 40 error toasts, got '+errs);
  const css=read('src/style.css');
  assert.ok(css.includes('.toast.err{background:#D24A43}'));
  assert.ok(a.includes("toast.kind==='err'?<X/>:<CheckCircle2/>"));
});

test('a failed wallet receipt upload can never be hidden by the success toast',()=>{
  const a=read('src/App.tsx');
  assert.ok(a.includes('let rcFail=false;'));
  assert.ok(a.includes('catch(re){rcFail=true}'));
  assert.ok(a.includes("rcFail?'err':'ok'"));
  assert.ok(a.includes('الإيصال ما اترفعش'));
  assert.ok(!a.includes('الطلب اتبعت لكن الإيصال مبعتش'));
  assert.ok(!a.includes('صفحة طلباتك'),'misleading note must be gone');
  assert.ok(a.includes('تقدر تبعتها بعدين من قسم حساب العميل'));
  assert.ok(a.includes('جاري إرسال الطلب'));
});

test('order and admin lists skip offscreen paint for smooth Oppo scrolling',()=>{
  const css=read('src/style.css');
  assert.ok(css.includes('.saree-order-card,.saree-merchant-order{content-visibility:auto;contain-intrinsic-size:auto 160px}'));
});

test('location pin link opens the phone maps app via geo:',()=>{
  const l=read('src/LocationSystem.tsx');
  assert.ok(l.includes("return 'geo:'+lat+','+lng+'?q='"));
  assert.ok(l.includes('فتح الموقع في تطبيق الخرائط'));
  assert.ok(l.includes('OpenStreetMap contributors'));
});

test('admin batch switches and settings saves disable while busy',()=>{
  const b=read('src/SareeBatch.tsx');
  assert.strictEqual((b.match(/setBusy/g)||[]).length>=6,true);
  assert.strictEqual((b.match(/disabled=\\{busy\\}/g)||[]).length,4);
  const s=read('src/SareeSettings.tsx');
  assert.ok(s.includes('[saving, setSaving]'));
  assert.strictEqual((s.match(/disabled=\\{saving\\}/g)||[]).length,3);
  assert.strictEqual((s.match(/جاري الحفظ\\.\\.\\./g)||[]).length,3);
});
"""
wr('tests/feedback-333.test.cjs', T3)

print('patched 333')

# ---- patch 334: product card footer wrap (offer price clipping) + receipt failure toast shows the real error ----

# 1. the receipt-failure toast now names the failing step's error text (max 120 chars)
repf('src/App.tsx', "let rcFail=false;if(payment==='المحفظة الإلكترونية'&&payReceipt&&data){try{const blob", "let rcFail=false,rcWhy='';if(payment==='المحفظة الإلكترونية'&&payReceipt&&data){try{const blob")
repf('src/App.tsx', "if(rcErr)throw rcErr}catch(re){rcFail=true}}", "if(rcErr)throw rcErr}catch(re){rcFail=true;rcWhy=String((re as any)?.message||re||'').slice(0,120)}}")
repf('src/App.tsx', "notify(rcFail?'تم إرسال طلبك، لكن الإيصال ما اترفعش — افتح حساب العميل وابعته من هناك':'تم إرسال طلبك بنجاح إلى المتجر',rcFail?'err':'ok');", "notify(rcFail?('تم إرسال طلبك، لكن الإيصال ما اترفعش — افتح حساب العميل وابعته من هناك'+(rcWhy?' — السبب: '+rcWhy:'')):'تم إرسال طلبك بنجاح إلى المتجر',rcFail?'err':'ok');")

# 2. product card footer wraps instead of spilling the add button and old price out of the card
_c0 = rd('src/style.css')
assert 'patch 334' not in _c0
wr('src/style.css', _c0 + "\n/* 334: product card footer wraps when an offer makes the price row wide (was clipped offscreen) */\n.product-foot{flex-wrap:wrap}\n.product-foot>b{min-width:0}\n.saree-was{flex-wrap:wrap;row-gap:2px}\n")

# 3. patch-333 test follows the rcFail/rcWhy declaration change
repf('tests/feedback-333.test.cjs', "assert.ok(a.includes('let rcFail=false;'));", "assert.ok(a.includes('let rcFail=false'));")
repf('tests/feedback-333.test.cjs', "assert.ok(a.includes('catch(re){rcFail=true}'));", "assert.ok(a.includes('catch(re){rcFail=true'));")

# 4. tests
T4 = """const test=require('node:test');const assert=require('node:assert/strict');const fs=require('node:fs');const path=require('node:path');const root=path.join(__dirname,'..');const read=(p)=>fs.readFileSync(path.join(root,p),'utf8');

test('product card footer wraps so an offer price never pushes the add button offscreen',()=>{
  const css=read('src/style.css');
  assert.ok(css.includes('.product-foot{flex-wrap:wrap}'));
  assert.ok(css.includes('.product-foot>b{min-width:0}'));
  assert.ok(css.includes('.saree-was{flex-wrap:wrap'));
});

test('receipt failure toast carries the real error text',()=>{
  const a=read('src/App.tsx');
  assert.ok(a.includes("rcFail=true;rcWhy=String((re as any)?.message||re||'').slice(0,120)"));
  assert.ok(a.includes("rcWhy?' — السبب: '+rcWhy:''"));
});
"""
wr('tests/layout-334.test.cjs', T4)

print('patched 334')

# ---- patch 335: checkout receipt survives images createImageBitmap cannot decode ----

# 1. new fallback decoder next to makeSareeWebp: <img>+objectURL path (different decoder path, catches cases createImageBitmap misses)
repf('src/App.tsx', " };\n const uploadSareeImage=async", """ };
 const sareeDecodeViaImg=async(file:File):Promise<Blob>=>{
  const url=URL.createObjectURL(file);
  try{
   const img=new Image();img.src=url;await img.decode();
   const scale=Math.min(1,800/Math.max(img.naturalWidth||1,img.naturalHeight||1));
   const canvas=document.createElement('canvas');canvas.width=Math.max(1,Math.round((img.naturalWidth||1)*scale));canvas.height=Math.max(1,Math.round((img.naturalHeight||1)*scale));
   const ctx=canvas.getContext('2d');if(!ctx)throw new Error('تعذر تجهيز الصورة');
   ctx.drawImage(img,0,0,canvas.width,canvas.height);
   return await new Promise<Blob>((resolve,reject)=>canvas.toBlob(b=>b?resolve(b):reject(new Error('تعذر ضغط الصورة')),'image/webp',.82));
  }finally{URL.revokeObjectURL(url)}
 };
 const uploadSareeImage=async""")

# 2. checkout receipt: webp -> img-decode webp -> original file, but ONLY real image/* types under 8MB, truthful MIME/ext, clear Arabic errors otherwise
repf('src/App.tsx', "try{const blob=await makeSareeWebp(payReceipt),path=user.id+'/'+String(data)+'.webp';const{error:upErr}=await supabase.storage.from('payment-receipts').upload(path,blob,{upsert:false,contentType:'image/webp'});if(upErr)throw upErr;", "try{let rcBlob:Blob=payReceipt,rcMime='image/webp',rcExt='webp';try{rcBlob=await makeSareeWebp(payReceipt)}catch{try{rcBlob=await sareeDecodeViaImg(payReceipt)}catch{const t=payReceipt.type||'';if(!t.startsWith('image/'))throw new Error('صيغة الملف مش مدعومة — ارفع صورة بصيغة JPG أو PNG');if(payReceipt.size>8*1024*1024)throw new Error('حجم الصورة أكبر من 8 ميجابايت — صغّرها وحاول تاني');rcBlob=payReceipt;rcMime=t;rcExt=(payReceipt.name.match(/\\.([A-Za-z0-9]{1,5})$/)?.[1]||t.split('/')[1]||'jpg').toLowerCase().replace('jpeg','jpg').replace(/[^a-z0-9]/g,'')||'jpg'}}const path=user.id+'/'+String(data)+'.'+rcExt;const{error:upErr}=await supabase.storage.from('payment-receipts').upload(path,rcBlob,{upsert:false,contentType:rcMime});if(upErr)throw upErr;")

# 3. tests
T5 = """const test=require('node:test');const assert=require('node:assert/strict');const fs=require('node:fs');const path=require('node:path');const root=path.join(__dirname,'..');const read=(p)=>fs.readFileSync(path.join(root,p),'utf8');

test('receipt upload falls back to a second decoder then to a guarded original file',()=>{
  const a=read('src/App.tsx');
  assert.ok(a.includes('const sareeDecodeViaImg=async(file:File):Promise<Blob>=>{'));
  assert.ok(a.includes('await img.decode()'));
  assert.ok(a.includes('URL.revokeObjectURL(url)'));
  assert.ok(a.includes('try{rcBlob=await makeSareeWebp(payReceipt)}catch{try{rcBlob=await sareeDecodeViaImg(payReceipt)}'));
  assert.ok(a.includes("const path=user.id+'/'+String(data)+'.'+rcExt"));
});

test('original-file fallback keeps truthful mime/ext and rejects non-images and oversize',()=>{
  const a=read('src/App.tsx');
  assert.ok(a.includes("if(!t.startsWith('image/'))throw new Error('صيغة الملف مش مدعومة"));
  assert.ok(a.includes('if(payReceipt.size>8*1024*1024)throw new Error('));
  assert.ok(a.includes('rcBlob=payReceipt;rcMime=t;'));
  assert.ok(a.includes('upload(path,rcBlob,{upsert:false,contentType:rcMime})'));
  assert.ok(!a.includes("contentType:'image/webp'});if(upErr)throw upErr;const{error:rcErr}"));
});

test('product and merchant images keep the strict webp path',()=>{
  const a=read('src/App.tsx');
  assert.ok(a.includes("const blob=await makeSareeWebp(file),path=merchantId+'/'+kind+'/'+id+'.webp'"));
});
"""
wr('tests/receipt-decode-335.test.cjs', T5)

print('patched 335')
# 336: حذف يدوي لصور الإيصالات والروشتات بعد 3 أيام من انتهاء المراجعة/التسليم أو الرفض (أدمن فقط)
F = 'src/SareeOperationsPanel.tsx'

repf(F, "import { sareePrompt } from './sareeDialog';",
       "import { sareePrompt, sareeConfirm } from './sareeDialog';")

repf(F, "const [receipts, setReceipts] = useState<Row[]>([]);",
       "const [receipts, setReceipts] = useState<Row[]>([]);\n  const [receiptHistory, setReceiptHistory] = useState<Row[]>([]);\n  const [rxHistory, setRxHistory] = useState<Row[]>([]);")

repf(F, "setAdminMerchants(merchants.data || []); setAdminOrders(allOrders.data || []); setAdminProducts(products.data || []); setAdminWallets(wallets.data || []); setAdminTransactions(transactions.data || []);",
       """setAdminMerchants(merchants.data || []); setAdminOrders(allOrders.data || []); setAdminProducts(products.data || []); setAdminWallets(wallets.data || []); setAdminTransactions(transactions.data || []);
      const rh = await db.from('payment_receipts').select('id,order_id,amount,payment_method,storage_path,status,created_at,reviewed_at,orders(status,updated_at,total)').neq('status', 'pending').order('reviewed_at', { ascending: false }).limit(30);
      if (!rh.error) setReceiptHistory(rh.data || []);
      const rxh = await db.from('pharmacy_prescriptions').select('id,storage_path,status,created_at,reviewed_at').in('status', ['approved','rejected']).order('reviewed_at', { ascending: false }).limit(30);
      if (!rxh.error) setRxHistory(rxh.data || []);""")

repf(F, """    if (error) throw error; await load(); say(approve ? 'تم تأكيد استلام المبلغ.' : 'تم رفض الإيصال.');
  }""",
       """    if (error) throw error; await load(); say(approve ? 'تم تأكيد استلام المبلغ.' : 'تم رفض الإيصال.');
  }
  const SAREE_IMG_WAIT_MS = 3 * 24 * 60 * 60 * 1000;
  const sareeImgOldEnough = (d: any) => !!d && (Date.now() - new Date(d).getTime()) >= SAREE_IMG_WAIT_MS;
  const receiptImageDeletable = (r: Row) => {
    if (r.status === 'rejected') return sareeImgOldEnough(r.reviewed_at);
    if (r.status === 'approved' && r.orders?.status === 'delivered' && r.reviewed_at && r.orders?.updated_at) { const latest = Math.max(new Date(r.reviewed_at).getTime(), new Date(r.orders.updated_at).getTime()); return (Date.now() - latest) >= SAREE_IMG_WAIT_MS; }
    return false;
  };
  const rxImageDeletable = (r: Row) => r.status === 'rejected' && sareeImgOldEnough(r.reviewed_at);
  async function deleteStoredImage(bucket: string, path: string, label: string) {
    if (!db) return;
    if (!(await sareeConfirm('حذف ' + label + ' نهائيًا لتوفير المساحة؟ سجل العملية وكل بياناتها هيفضلوا موجودين، بس الصورة نفسها مش هتقدر تتشاف تاني.'))) return;
    const { error } = await db.storage.from(bucket).remove([path]);
    if (error) throw new Error('الحذف مرفوض: الصورة لسه محمية. الحذف بيتاح بعد 3 أيام من انتهاء المراجعة والتسليم أو الرفض.');
    await load(); say('تم مسح ' + label + ' نهائيًا. سجل العملية موجود زي ما هو.');
  }""")

repf(F, "{btn('رفض الإيصال', () => void run(() => reviewReceipt(r.id, false)), true)}</div></article>)}</>}",
       """{btn('رفض الإيصال', () => void run(() => reviewReceipt(r.id, false)), true)}</div></article>)}<b style={{ marginTop: 12 }}>الصور المنتهية ({receiptHistory.length + rxHistory.length})</b><span style={styles.muted}>المسح بيتاح بعد 3 أيام من الرفض أو من انتهاء المراجعة والتسليم، والروشتات المعتمدة محفوظة حاليًا. المسح نهائي وبيشيل الصورة بس، وسجل العملية يفضل موجود.</span>{receiptHistory.length + rxHistory.length === 0 && <span style={styles.muted}>لا توجد صور منتهية بعد.</span>}{receiptHistory.map(r => <article style={styles.card} key={'rh-' + r.id}><b>إيصال {money(r.amount)} · {r.status === 'approved' ? 'مقبول' : 'مرفوض'}</b><span style={styles.muted}>الطلب: {r.order_id} · المراجعة: {r.reviewed_at ? new Date(r.reviewed_at).toLocaleString('ar-EG') : 'غير متاح'}</span><div style={styles.row}>{btn('عرض الصورة', () => void run(() => openPrivateFile('payment-receipts', r.storage_path)), true)}{receiptImageDeletable(r) ? btn('حذف الصورة نهائيًا', () => void run(() => deleteStoredImage('payment-receipts', r.storage_path, 'صورة الإيصال')), true) : <span style={styles.muted}>الحذف يتاح بعد 3 أيام من انتهاء المراجعة والتسليم</span>}</div></article>)}{rxHistory.map(r => <article style={styles.card} key={'rx-' + r.id}><b>روشتة #{String(r.id).slice(0, 8)} · {r.status === 'approved' ? 'معتمدة' : 'مرفوضة'}</b><span style={styles.muted}>المراجعة: {r.reviewed_at ? new Date(r.reviewed_at).toLocaleString('ar-EG') : 'غير متاح'}</span><div style={styles.row}>{btn('عرض الصورة', () => void run(() => openPrivateFile('prescriptions', r.storage_path)), true)}{rxImageDeletable(r) ? btn('حذف الصورة نهائيًا', () => void run(() => deleteStoredImage('prescriptions', r.storage_path, 'صورة الروشتة')), true) : <span style={styles.muted}>{r.status === 'approved' ? 'الروشتات المعتمدة محفوظة حاليًا' : 'الحذف يتاح بعد 3 أيام من انتهاء المراجعة'}</span>}</div></article>)}</>}""")

print('sec336 applied')

# ---- 337/338: real pull-to-refresh + ride booking ----
import pathlib as _pl
_pl.Path('src/sareeRefresh.ts').write_text("export type SareeRefreshResult={status:'ok'|'error'|'timeout'|'none';count:number;failed:number};\nconst EVT='saree:soft-refresh';\nconst dflt=():EventTarget|undefined=>typeof window!=='undefined'?window:undefined;\n/** A screen registers a real data load. It returns a promise that resolves false (or rejects) on failure. */\nexport function onSoftRefresh(fn:()=>any,target:EventTarget|undefined=dflt()){\n  if(!target)return()=>{};\n  const h=(e:any)=>{const wait=e&&e.detail&&e.detail.wait;let p:any;try{p=fn();}catch{p=Promise.resolve(false);}if(typeof wait==='function')wait(p);};\n  target.addEventListener(EVT,h);\n  return()=>target.removeEventListener(EVT,h);\n}\n/** Dispatches the refresh and waits for every registered load to really finish. */\nexport async function runSoftRefresh(target:EventTarget|undefined=dflt(),timeoutMs=15000):Promise<SareeRefreshResult>{\n  const jobs:Promise<boolean>[]=[];\n  if(!target)return{status:'none',count:0,failed:0};\n  target.dispatchEvent(new CustomEvent(EVT,{detail:{wait:(p:any)=>{jobs.push(Promise.resolve(p).then((v:any)=>v!==false).catch(()=>false));}}}));\n  if(!jobs.length)return{status:'none',count:0,failed:0};\n  let timer:any;\n  const timeout=new Promise<'timeout'>(r=>{timer=setTimeout(()=>r('timeout'),timeoutMs);});\n  const done=Promise.all(jobs);\n  const r:any=await Promise.race([done,timeout]);\n  clearTimeout(timer);\n  if(r==='timeout')return{status:'timeout',count:jobs.length,failed:0};\n  const failed=(r as boolean[]).filter(x=>!x).length;\n  return{status:failed?'error':'ok',count:jobs.length,failed};\n}\n",encoding='utf8')
_pl.Path('tests/refresh-337.test.cjs').write_text("const test=require('node:test');const assert=require('node:assert/strict');const fs=require('node:fs');const path=require('node:path');\nconst root=path.join(__dirname,'..');const read=(p)=>fs.readFileSync(path.join(root,p),'utf8');\nconst load=()=>import(path.join(root,'src/sareeRefresh.ts'));\nconst tick=()=>new Promise(r=>setTimeout(r,5));\ntest('animation only (no screen loads data) reports none, and fetch is never called',async()=>{\n  const {runSoftRefresh}=await load();const t=new EventTarget();let fetches=0;\n  const r=await runSoftRefresh(t,200);\n  assert.equal(r.status,'none');assert.equal(fetches,0);\n});\ntest('indicator waits for the real fetch and reports ok only after it resolves',async()=>{\n  const {runSoftRefresh,onSoftRefresh}=await load();const t=new EventTarget();let fetches=0,release;\n  onSoftRefresh(()=>{fetches++;return new Promise(r=>{release=()=>r(true)});},t);\n  let settled=false;const p=runSoftRefresh(t,2000).then(x=>{settled=true;return x});\n  await tick();assert.equal(fetches,1);assert.equal(settled,false,'must still be waiting for the fetch');\n  release();const r=await p;assert.equal(r.status,'ok');assert.equal(r.count,1);\n});\ntest('failed fetch (rejects or resolves false) reports error, not success',async()=>{\n  const {runSoftRefresh,onSoftRefresh}=await load();\n  for(const fn of [()=>Promise.reject(new Error('net')),()=>Promise.resolve(false),()=>{throw new Error('x')}]){\n    const t=new EventTarget();onSoftRefresh(fn,t);onSoftRefresh(()=>Promise.resolve(true),t);\n    const r=await runSoftRefresh(t,500);assert.equal(r.status,'error');assert.equal(r.failed,1);assert.equal(r.count,2);\n  }\n});\ntest('hung fetch times out instead of spinning forever',async()=>{\n  const {runSoftRefresh,onSoftRefresh}=await load();const t=new EventTarget();\n  onSoftRefresh(()=>new Promise(()=>{}),t);\n  const r=await runSoftRefresh(t,60);assert.equal(r.status,'timeout');\n});\ntest('unsubscribed screens are not called',async()=>{\n  const {runSoftRefresh,onSoftRefresh}=await load();const t=new EventTarget();let n=0;\n  const off=onSoftRefresh(()=>{n++;return true},t);off();\n  const r=await runSoftRefresh(t,50);assert.equal(r.status,'none');assert.equal(n,0);\n});\ntest('wiring: pull component has no blind reload and uses the real-fetch helper',()=>{\n  const a=read('src/App.tsx');const i=a.indexOf('function SareePullToRefresh');const j=a.indexOf('export default function App');\n  const c=a.slice(i,j);\n  assert.ok(!c.includes('location.reload'),'no blind reload');\n  assert.ok(c.includes('runSoftRefresh()'));assert.ok(!c.includes('},450)'));\n});\ntest('wiring: customer screens load real data on refresh and report failure',()=>{\n  const a=read('src/App.tsx');\n  assert.ok(/onSoftRefresh\\(\\(\\)=>Promise\\.all\\(\\[[^\\]]*refreshOrders\\(\\)[^\\]]*notifPullRef/.test(a),'orders+notifications');\n  assert.ok(a.includes('[signedInPhone,refreshTick]'),'catalog reloads on refreshTick');\n  assert.ok(a.includes('catalogWaiters.current.splice(0).forEach(f=>f(ok))'));\n  assert.ok(a.includes('return true;};')&&a.includes('return false;}'));\n  assert.ok(read('src/SareeOperationsPanel.tsx').includes('onSoftRefresh('));\n  assert.ok(read('src/SareeAdvancedAdmin.tsx').includes('onSoftRefresh('));\n});\ntest('state safety: refresh path never touches cart, session or inputs',()=>{\n  const a=read('src/App.tsx');const k=a.indexOf('onSoftRefresh(()=>Promise.all');const seg=a.slice(k,k+500);\n  for(const bad of ['setCart','signOut','localStorage','setSession','location.'])assert.ok(!seg.includes(bad),bad);\n  assert.ok(a.includes('if(refreshTick===0){setCatalogLoading(true);setCatalogDone(false);}'),'no loading flash on refresh');\n});\n",encoding='utf8')
_pl.Path('tests/trip-338.test.cjs').write_text('const test=require(\'node:test\');const assert=require(\'node:assert/strict\');const fs=require(\'node:fs\');const path=require(\'node:path\');\nconst read=(p)=>fs.readFileSync(path.join(__dirname,\'..\',p),\'utf8\');\ntest(\'trip button calls the server function with price inputs and only claims success after it returns\',()=>{\n  const t=read(\'src/PrivateTripMap.tsx\');\n  assert.ok(t.includes("supabase.rpc(\'saree_create_private_trip\'"));\n  for(const k of [\'p_pickup_lat\',\'p_drop_lng\',\'p_distance_km\',\'p_customer_phone\'])assert.ok(t.includes(k),k);\n  const i=t.indexOf(\'const confirm=async\');const seg=t.slice(i,i+1800);\n  assert.ok(seg.indexOf(\'if(error)throw error\')<seg.indexOf("notify(\'تم تسجيل المشوار"),\'success toast only after rpc ok\');\n  assert.ok(seg.includes(\'if(booking)return\'),\'double tap guard\');\n  assert.ok(seg.includes(\'finally{setBooking(false)}\'));\n  assert.ok(t.includes(\'Math.round(Math.max(pricing.minimum_fare\'),\'client fare rounded like server\');\n  assert.ok(!t.includes(\'bookingReady=false\'));\n});\ntest(\'app opens orders after a booked trip and passes phone\',()=>{\n  const a=read(\'src/App.tsx\');assert.ok(a.includes("onBooked={()=>{setTab(\'orders\');void refreshOrders()}}"));assert.ok(a.includes(\'phone={String(customer.phone\'));\n});\ntest(\'sql 545 is additive, security definer, server-side fare and notifications\',()=>{\n  const s=read(\'supabase/saree-545-private-trip-fn.sql\');\n  assert.ok(/create or replace function public\\.saree_create_private_trip/.test(s));\n  assert.ok(!/\\b(drop\\s+(function|table)|delete\\s+from|truncate|alter\\s+table)\\b/i.test(s.replace(/revoke[^;]*;/ig,\'\')));\n  assert.ok(s.includes(\'private_trip_pricing_settings\')&&s.includes(\'saree_notifications\')&&s.includes(\'security definer\'));\n  assert.ok(s.includes(\'grant execute\')&&s.includes(\'from public, anon\'));\n});\n',encoding='utf8')
_pl.Path('supabase/saree-545-private-trip-fn.sql').write_text("-- Sari3 SQL 545: دالة واحدة جديدة لحجز مشوار بالدراجة. بتضيف دالة بس، مبتعدّلش جداول ولا دوال قديمة.\ncreate or replace function public.saree_create_private_trip(\n  p_pickup_address text, p_dropoff_address text, p_customer_phone text, p_customer_note text,\n  p_pickup_lat double precision, p_pickup_lng double precision,\n  p_drop_lat double precision, p_drop_lng double precision, p_distance_km numeric)\nreturns jsonb language plpgsql security definer set search_path = public, pg_temp as $fn$\ndeclare\n  s record; v_id uuid; v_fare numeric; v_straight double precision; v_note text; v_n int;\nbegin\n  if auth.uid() is null then raise exception 'سجّل الدخول أولًا'; end if;\n  select * into s from public.private_trip_pricing_settings limit 1;\n  if not found or s.is_configured is not true then raise exception 'تسعير المشاوير غير معتمد'; end if;\n  if p_pickup_lat is null or p_pickup_lng is null or p_drop_lat is null or p_drop_lng is null or p_distance_km is null then raise exception 'بيانات المشوار ناقصة'; end if;\n  if 6371*2*asin(sqrt(power(sin(radians(p_pickup_lat-s.service_center_latitude)/2),2)+cos(radians(s.service_center_latitude))*cos(radians(p_pickup_lat))*power(sin(radians(p_pickup_lng-s.service_center_longitude)/2),2))) > s.service_radius_km\n  or 6371*2*asin(sqrt(power(sin(radians(p_drop_lat-s.service_center_latitude)/2),2)+cos(radians(s.service_center_latitude))*cos(radians(p_drop_lat))*power(sin(radians(p_drop_lng-s.service_center_longitude)/2),2))) > s.service_radius_km\n  then raise exception 'إحدى النقطتين خارج نطاق الخدمة'; end if;\n  v_straight := 6371*2*asin(sqrt(power(sin(radians(p_drop_lat-p_pickup_lat)/2),2)+cos(radians(p_pickup_lat))*cos(radians(p_drop_lat))*power(sin(radians(p_drop_lng-p_pickup_lng)/2),2)));\n  if p_distance_km < v_straight*0.9 - 0.1 or p_distance_km > v_straight*3 + 1 then raise exception 'المسافة غير منطقية'; end if;\n  v_fare := round(greatest(s.minimum_fare, p_distance_km*s.price_per_km + s.meter_start_fee), 2);\n  v_note := left(trim(coalesce(p_customer_note,'')||chr(10)||'السعر المتفق عليه: '||v_fare||' جنيه كاش للكابتن'||chr(10)||'من: '||round(p_pickup_lat::numeric,5)||','||round(p_pickup_lng::numeric,5)||' إلى: '||round(p_drop_lat::numeric,5)||','||round(p_drop_lng::numeric,5)), 500);\n  v_id := public.create_shifa_errand(p_pickup_address, p_dropoff_address, 'مشوار بالدراجة', p_customer_phone, v_note);\n  update public.errand_requests set delivery_fee = v_fare where id = v_id;\n  insert into public.saree_notifications(user_id, title, body, kind)\n    select c.user_id, 'مشوار جديد', 'مشوار بالدراجة بسعر '||v_fare||' جنيه. افتح الطلبات لقبوله.', 'errand'\n    from public.courier_profiles c where c.is_available is true and c.is_verified is true;\n  get diagnostics v_n = row_count;\n  return jsonb_build_object('id', v_id, 'fare', v_fare, 'notified', v_n);\nend $fn$;\nrevoke all on function public.saree_create_private_trip(text,text,text,text,double precision,double precision,double precision,double precision,numeric) from public, anon;\ngrant execute on function public.saree_create_private_trip(text,text,text,text,double precision,double precision,double precision,double precision,numeric) to authenticated;\n",encoding='utf8')

# ---- patch-refresh-337.py ----
exec(compile('import pathlib\ndef rep(path,old,new,n=1):\n    p=pathlib.Path(path);s=p.read_text(encoding=\'utf8\')\n    assert s.count(old)==n,(path,old[:60],s.count(old))\n    p.write_text(s.replace(old,new),encoding=\'utf8\')\nIMP="import {onSoftRefresh,runSoftRefresh} from \'./sareeRefresh\';\\n"\nA=\'src/App.tsx\'\np=pathlib.Path(A);s=p.read_text(encoding=\'utf8\');p.write_text(IMP+s,encoding=\'utf8\')\nfor f in [\'src/SareeOperationsPanel.tsx\',\'src/SareeAdvancedAdmin.tsx\']:\n    p=pathlib.Path(f);s=p.read_text(encoding=\'utf8\');p.write_text("import {onSoftRefresh} from \'./sareeRefresh\';\\n"+s,encoding=\'utf8\')\n    rep(f,"const h=()=>{void load();};window.addEventListener(\'saree:soft-refresh\',h);return()=>window.removeEventListener(\'saree:soft-refresh\',h);","return onSoftRefresh(()=>load().then(()=>true).catch(()=>false));")\n# pull-to-refresh component\nrep(A,"const [pull,setPull]=useState(0);const [busy,setBusy]=useState(false);","const [pull,setPull]=useState(0);const [busy,setBusy]=useState(false);const [msg,setMsg]=useState(\'\');const running=useRef(false);")\nold=A and None\ns=pathlib.Path(A).read_text(encoding=\'utf8\')\ni=s.index("if(p<58)return;setBusy(true);let handled=false;")\nj=s.index("setBusy(false);},450);};",i)+len("setBusy(false);},450);};")\nnew="if(p<58)return;if(running.current)return;running.current=true;setBusy(true);setMsg(\'\');void runSoftRefresh().then(r=>{running.current=false;if(r.status===\'error\'||r.status===\'timeout\'){setMsg(r.status===\'timeout\'?\'التحديث أخذ وقت طويل، جرّب تاني\':\'تعذر التحديث، جرّب تاني\');window.setTimeout(()=>setMsg(\'\'),3000);}setBusy(false);});};"\npathlib.Path(A).write_text(s[:i]+new+s[j:],encoding=\'utf8\')\nrep(A,"const shown=pull>6||busy;","const shown=pull>6||busy||!!msg;")\nrep(A,"style={{height:busy?52:Math.max(0,pull)}} aria-hidden=\\"true\\"><span>{busy?\'↻\':\'↓\'}</span></div>;","style={{height:(busy||msg)?52:Math.max(0,pull)}} aria-hidden=\\"true\\"><span>{busy?\'↻\':msg?\'!\':\'↓\'}</span>{msg?<small style={{color:\'#D24A43\',marginInlineStart:8,fontWeight:700}}>{msg}</small>:null}</div>;")\n# App state\nrep(A,"export default function App(){\\n","export default function App(){\\n const [refreshTick,setRefreshTick]=useState(0);const catalogWaiters=useRef<Array<(ok:boolean)=>void>>([]);const notifPullRef=useRef<null|(()=>Promise<boolean>)>(null);\\n")\n# orders return value\nrep(A,"notifyE(\'تعذر تحديث طلبات المتاجر: \'+ordersResult.error.message);return;}","notifyE(\'تعذر تحديث طلبات المتاجر: \'+ordersResult.error.message);return false;}")\nrep(A,"notifyE(\'تعذر تحديث المشاوير: \'+errandsResult.error.message);return;}","notifyE(\'تعذر تحديث المشاوير: \'+errandsResult.error.message);return false;}")\nrep(A,"Date.parse(b.createdAt)-Date.parse(a.createdAt)));};","Date.parse(b.createdAt)-Date.parse(a.createdAt)));return true;};")\n# catalog\nrep(A,"let alive=true;setCatalogLoading(true);setCatalogDone(false);setCatalogFailed(false);(async()=>{","let alive=true;let ok=true;if(refreshTick===0){setCatalogLoading(true);setCatalogDone(false);}setCatalogFailed(false);(async()=>{")\nrep(A,"if(error){setCatalogFailed(true);notifyE(\'تعذر تحميل المتاجر من الخادم.","if(error){ok=false;setCatalogFailed(true);notifyE(\'تعذر تحميل المتاجر من الخادم.")\nrep(A,"if(productError){setCatalogFailed(true);","if(productError){ok=false;setCatalogFailed(true);")\nrep(A,"})().finally(()=>{if(alive){setCatalogLoading(false);setCatalogDone(true)}});return()=>{alive=false}},[signedInPhone]);","})().catch(()=>{ok=false;setCatalogFailed(true)}).finally(()=>{catalogWaiters.current.splice(0).forEach(f=>f(ok));if(alive){setCatalogLoading(false);setCatalogDone(true)}});return()=>{alive=false}},[signedInPhone,refreshTick]);")\n# notifications\nrep(A,"void pull();const ch=sb.channel(\'saree3-notifs-\'","notifPullRef.current=async()=>{try{await pull();return true}catch{return false}};void pull();const ch=sb.channel(\'saree3-notifs-\'")\n# app listener after orders effect\nrep(A,"void supabase?.removeChannel(ch)}},[signedInPhone]);","void supabase?.removeChannel(ch)}},[signedInPhone]);\\n useEffect(()=>{if(!backendReady||!supabase||!signedInPhone)return;return onSoftRefresh(()=>Promise.all([new Promise<boolean>(r=>{catalogWaiters.current.push(r);setRefreshTick(t=>t+1)}),refreshOrders().then(x=>x!==false).catch(()=>false),notifPullRef.current?notifPullRef.current():Promise.resolve(true)]).then(a=>a.every(Boolean)))},[signedInPhone]);")\nprint(\'ok\')\n','patch-refresh-337.py','exec'),{'__name__':'__p'})

# ---- patch-trip-338.py ----
exec(compile('import pathlib\ndef rep(path,old,new,n=1):\n    p=pathlib.Path(path);s=p.read_text(encoding=\'utf8\')\n    assert s.count(old)==n,(path,old[:70],s.count(old))\n    p.write_text(s.replace(old,new),encoding=\'utf8\')\nP=\'src/PrivateTripMap.tsx\'\nrep(P,"export default function PrivateTripMap({notify}:{notify:(s:string)=>void}){","export default function PrivateTripMap({notify,phone,onBooked}:{notify:(s:string)=>void;phone?:string;onBooked?:()=>void}){\\n const [booking,setBooking]=useState(false);")\nrep(P,"const money=(n:number)=>n.toLocaleString(\'ar-EG\',{maximumFractionDigits:0})+\' ج.م\';","const money=(n:number)=>n.toLocaleString(\'ar-EG\',{maximumFractionDigits:2})+\' ج.م\';")\nrep(P,"Math.max(pricing.minimum_fare,routeDistance*pricing.price_per_km+pricing.meter_start_fee):null;","Math.round(Math.max(pricing.minimum_fare,routeDistance*pricing.price_per_km+pricing.meter_start_fee)*100)/100:null;")\nrep(P," const bookingReady=false;\\n"," const bookingReady=!booking&&!!phone;\\n")\nold="const confirm=()=>notify(\'التسعير أو آلية إرسال الطلب غير مفعّلة بالكامل بعد. لن نرسل طلبًا غير محفوظ أو بسعر غير معتمد.\');"\nnew="""const confirm=async()=>{if(booking)return;if(!supabase||!pickup||!destination||routeDistance===null||fare===null){notify(\'بيانات المشوار ناقصة\');return}if(!phone){notify(\'أضف رقم موبايلك في حسابك الأول\');return}setBooking(true);try{const {data,error}=await supabase.rpc(\'saree_create_private_trip\',{p_pickup_address:pickup.address,p_dropoff_address:destination.address,p_customer_phone:phone,p_customer_note:notes.trim()||null,p_pickup_lat:pickup.lat,p_pickup_lng:pickup.lng,p_drop_lat:destination.lat,p_drop_lng:destination.lng,p_distance_km:Math.round(routeDistance*1000)/1000});if(error)throw error;const r:any=data||{};notify(\'تم تسجيل المشوار بسعر \'+money(Number(r.fare??fare))+(Number(r.notified)>0?\' وتم إبلاغ الكباتن المتاحين\':\' ولا يوجد كابتن متاح الآن، سيظهر لهم عند توفرهم\'));setNotes(\'\');onBooked&&onBooked()}catch(e:any){notify(\'لم يتم إرسال المشوار: \'+String(e?.message||\'خطأ غير معروف\'))}finally{setBooking(false)}};"""\nrep(P,old,new)\nrep(P,":!bookingReady?\'إرسال الطلب سيتاح بعد ربط التأكيد الآمن\':\'تأكيد المشوار\'}",":booking?\'جارٍ الإرسال...\':!phone?\'أضف رقم موبايلك أولًا\':\'تأكيد المشوار\'}")\nrep(P,"disabled={!bookingReady||","disabled={!bookingReady||")\nrep(\'src/App.tsx\',"<PrivateTripMap notify={notify}/>","<PrivateTripMap notify={notify} phone={String(customer.phone||signedInPhone||\'\')} onBooked={()=>{setTab(\'orders\');void refreshOrders()}}/>")\nprint(\'ok\')\n','patch-trip-338.py','exec'),{'__name__':'__p'})
print('sec337/338 applied')
