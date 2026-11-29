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
wr('src/style.css', c)
print('patch-launch-324 applied ok')
