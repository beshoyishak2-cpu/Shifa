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
print('patch-launch-324 applied ok')
