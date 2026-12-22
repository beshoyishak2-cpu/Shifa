#!/usr/bin/env python3
"""Sari3 patch: load a store's items when it opens, and search on the server.

Before this patch the app pulled every product of every store at boot: heavy on
data for the customer, and it only worked because the whole catalog fitted in a
few pages. Now:
  * boot loads the stores only,
  * opening a store loads that store's items,
  * search goes through saree_search_products (Arabic-normalised, indexed),
  * the cart / favourites / «الأكثر طلباً» rows load just the items they name,
  * the «عروض» chip on a store card comes from one small offers query,
  * the admin products counter is a server count.

Nothing that is already on screen changes shape. Idempotent: running twice
changes nothing.
"""
import pathlib
import sys

ROOT = pathlib.Path.cwd()
APP = ROOT / "src" / "App.tsx"

ANCHOR_HELPERS = "const S3P_FULL="
ANCHOR_BOOT_TAIL = ",[signedInPhone,currentUserId,refreshTick,merchantIds.join(',')]);"

HELPERS = (
    "const sareeCatRef=useRef<Map<string,string>>(new Map());\n"
    "const [sareeStoreLoad,setSareeStoreLoad]=useState(false);\n"
    "const [sareeOfferStores,setSareeOfferStores]=useState<string[]>([]);\n"
    "const [sareeSearchHits,setSareeSearchHits]=useState<Product[]>([]);\n"
    "const [sareeProdCount,setSareeProdCount]=useState<number|null>(null);\n"
    "const sareeMapRow=(p:any):Product=>({id:p.id,storeId:p.merchant_id,name:p.name,"
    "description:p.description||'',price:Number(p.price||0),unit:p.unit||'قطعة',emoji:p.emoji||'📦',"
    "category:sareeCatRef.current.get(p.category_id)||'عام',sectionId:p.category_id||null,"
    "imageUrl:p.image_url||undefined,available:Boolean(p.is_available),"
    "leadTime:Number(p.lead_time_minutes||0)||undefined,badge:sareeBadgeOf(p.badge),"
    "badgeStarts:p.badge_starts_on||undefined,badgeEnds:p.badge_ends_on||undefined,"
    "compareAt:p.compare_at_price==null?undefined:Number(p.compare_at_price),"
    "offerEnds:p.offer_ends_at||undefined});\n"
    "const sareeMergeRows=(prev:Product[],rows:any[])=>{const by=new Map(prev.map(p=>[p.id,p] as [string,Product]));"
    "rows.forEach((r:any)=>{const m=sareeMapRow(r);by.set(m.id,m)});return Array.from(by.values())};\n"
)

BOOT_FETCH_OLD = ("let prRes0:any=scopeIds.length?await sareeLoadAllProducts(S3P_FULL,(q:any)=>q.in('merchant_id',scopeIds))"
                  ":{data:[],error:null};")
BOOT_FETCH_NEW = "let prRes0:any={data:[],error:null};"

BOOT_FALLBACK_OLD = ("let prRes:any=prRes0;if(prRes.error)prRes=await sareeLoadAllProducts(S3P_MID,(q:any)=>q.in('merchant_id',ids));"
                     "if(prRes.error)prRes=await sareeLoadAllProducts(S3P_MIN,(q:any)=>q.in('merchant_id',ids));")
BOOT_FALLBACK_NEW = "let prRes:any=prRes0;"

SET_PRODUCTS_OLD = "offerEnds:p.offer_ends_at||undefined}));setProducts(mapped);"
SET_PRODUCTS_NEW = "offerEnds:p.offer_ends_at||undefined}));if(mapped.length)setProducts(mapped);"

CATREF_OLD = "const categoryMap=new Map((categoryRows||[]).map((c:any)=>[c.id,c.name_ar]));"
CATREF_NEW = "const categoryMap=new Map((categoryRows||[]).map((c:any)=>[c.id,c.name_ar]));sareeCatRef.current=categoryMap;"

EFFECTS = (
    "useEffect(()=>{if(!backendReady||!supabase||!selectedStore)return;const sb=supabase;let live=true;setSareeStoreLoad(true);"
    "void (async()=>{const r:any=await sareeLoadAllProducts(S3P_FULL,(q:any)=>q.eq('merchant_id',selectedStore));"
    "if(!live)return;if(Array.isArray(r.data)&&r.data.length)setProducts(v=>sareeMergeRows(v,r.data));setSareeStoreLoad(false)})()"
    ".catch(()=>{if(live)setSareeStoreLoad(false)});return()=>{live=false}},[backendReady,selectedStore,refreshTick]);\n"
    "useEffect(()=>{if(!backendReady||!supabase||!stores.length)return;const sb=supabase;let live=true;const ids=stores.map(s=>s.id);"
    "void (async()=>{const q=(cols:string)=>(sb as any).from('products').select(cols).in('merchant_id',ids).eq('is_available',true);"
    "const [a,b]:any[]=await Promise.all([q('merchant_id,price,compare_at_price').not('compare_at_price','is',null),"
    "q('merchant_id,offer_ends_at').not('offer_ends_at','is',null)]);if(!live)return;const now=Date.now();const ok=new Set<string>();"
    "((a&&a.data)||[]).forEach((p:any)=>{const ca=p.compare_at_price==null?null:Number(p.compare_at_price);"
    "if(ca!=null&&ca>Number(p.price||0))ok.add(String(p.merchant_id))});"
    "((b&&b.data)||[]).forEach((p:any)=>{const e=p.offer_ends_at?Date.parse(String(p.offer_ends_at)):NaN;"
    "if(!isNaN(e)&&e>now)ok.add(String(p.merchant_id))});setSareeOfferStores(Array.from(ok))})();return()=>{live=false}}"
    ",[backendReady,stores.map(s=>s.id).join(',')]);\n"
    "useEffect(()=>{if(!backendReady||!supabase||!signedInPhone)return;const sb=supabase;let live=true;"
    "void (async()=>{const r:any=await sb.from('products').select(S3P_FULL).eq('is_available',true)"
    ".order('created_at',{ascending:false}).limit(12);if(!live||r.error||!Array.isArray(r.data))return;"
    "setProducts(v=>sareeMergeRows(v,r.data))})();return()=>{live=false}},[backendReady,signedInPhone]);\n"
    "useEffect(()=>{const q=String(query||'').trim();if(!backendReady||!supabase||q.length<2){setSareeSearchHits([]);return;}"
    "const sb=supabase;let live=true;const t=window.setTimeout(()=>{void (async()=>{"
    "const r:any=await sb.rpc('saree_search_products',{p_q:q,p_limit:40});if(!live)return;"
    "if(r.error||!Array.isArray(r.data)){setSareeSearchHits([]);return;}"
    "setProducts(v=>sareeMergeRows(v,r.data));setSareeSearchHits(r.data.map(sareeMapRow))})()},250);"
    "return()=>{live=false;window.clearTimeout(t)}},[backendReady,query]);\n"
    "useEffect(()=>{if(!backendReady||!supabase||role!=='admin')return;const sb=supabase;let live=true;"
    "void (async()=>{const res:any=await sb.from('products').select('id',{count:'exact',head:true});"
    "if(live&&typeof res.count==='number')setSareeProdCount(res.count)})();return()=>{live=false}},[backendReady,role]);\n"
)

OFFER_OLD = ("const storeHasOffer=(id:string)=>products.some((p:Product)=>p.storeId===id&&p.available&&"
             "p.compareAt!=null&&p.compareAt>p.price&&(!p.offerEnds||Date.parse(String(p.offerEnds))>Date.now()));")
OFFER_NEW = "const storeHasOffer=(id:string)=>sareeOfferStores.includes(id);"

SEARCH_OLD = "products.filter(p=>p.available&&arMatch(`${p.name} ${p.description} ${p.category}`, query))"
SEARCH_NEW = "sareeSearchHits"

EMPTY_OLD = ('visibleProducts.length===0?<div className="saree-empty-cat" role="status"><Package size={28}/>'
             '<b>مفيش منتجات في القسم ده</b><small>جرّب قسم تاني أو «كل الأصناف».</small></div>:null}')
EMPTY_NEW = ('visibleProducts.length===0?(sareeStoreLoad?<div className="saree-empty-cat" role="status">'
             '<b>بيتحمّل…</b></div>:<div className="saree-empty-cat" role="status"><Package size={28}/>'
             '<b>مفيش منتجات في القسم ده</b><small>جرّب قسم تاني أو «كل الأصناف».</small></div>):null}')

STAT_OLD = '<Stat label="المنتجات" value={P.length.toString()}/>'
STAT_NEW = '<Stat label="المنتجات" value={(sareeProdCount==null?P.length:sareeProdCount).toString()}/>'


IDS_ANCHOR = "const popularItems=(()=>{"
IDS_EFFECT = (
    "useEffect(()=>{if(!backendReady||!supabase)return;const have=new Set(products.map(p=>p.id));const want=new Set<string>();"
    "cart.forEach(l=>want.add(l.productId));favProducts.forEach((id:string)=>want.add(id));topCounts.forEach(t=>want.add(t.id));"
    "const need=Array.from(want).filter(id=>id&&isUuid(id)&&!have.has(id));if(!need.length)return;const sb=supabase;let live=true;"
    "void (async()=>{const r:any=await sareeLoadAllProducts(S3P_FULL,(q:any)=>q.in('id',need));"
    "if(live&&Array.isArray(r.data)&&r.data.length)setProducts(v=>sareeMergeRows(v,r.data))})();return()=>{live=false}}"
    ",[backendReady,cart.map(l=>l.productId).join(','),favProducts.join(','),topCounts.map(t=>t.id).join(',')]);\n"
)

def main() -> int:
    if not APP.is_file():
        print("run this from the repository root (src/App.tsx not found)")
        return 2
    app = APP.read_text(encoding="utf-8")
    changed = False

    if "sareeSearchHits" not in app:
        i = app.find(ANCHOR_HELPERS)
        if i < 0:
            print("anchor not found: helpers")
            return 1
        app = app[:i] + HELPERS + app[i:]
        changed = True

    for old, new, label in (
        (BOOT_FETCH_OLD, BOOT_FETCH_NEW, "boot fetch"),
        (BOOT_FALLBACK_OLD, BOOT_FALLBACK_NEW, "boot fallbacks"),
        (SET_PRODUCTS_OLD, SET_PRODUCTS_NEW, "boot setProducts"),
        (OFFER_OLD, OFFER_NEW, "store offer chip"),
        (EMPTY_OLD, EMPTY_NEW, "empty state"),
        (STAT_OLD, STAT_NEW, "admin counter"),
    ):
        if old in app:
            app = app.replace(old, new, 1)
            changed = True
            print("patched:", label)
        elif new not in app:
            print("anchor not found:", label)
            return 1

    if CATREF_NEW not in app and CATREF_OLD in app:
        app = app.replace(CATREF_OLD, CATREF_NEW, 1)
        changed = True
        print("patched: category ref")

    if SEARCH_OLD in app:
        n = app.count(SEARCH_OLD)
        app = app.replace(SEARCH_OLD, SEARCH_NEW)
        changed = True
        print("patched: search results x%d" % n)
    elif app.count(SEARCH_NEW) < 2:
        print("anchor not found: search results")
        return 1

    if "saree_search_products" not in app:
        i = app.find(ANCHOR_BOOT_TAIL)
        if i < 0:
            print("anchor not found: boot effect tail")
            return 1
        i += len(ANCHOR_BOOT_TAIL)
        app = app[:i] + "\n" + EFFECTS + app[i:]
        changed = True
        print("inserted: lazy effects")

    if "const have=new Set(products.map(p=>p.id))" not in app:
        i = app.find(IDS_ANCHOR)
        if i < 0:
            print("anchor not found: popularItems")
            return 1
        app = app[:i] + IDS_EFFECT + app[i:]
        changed = True
        print("inserted: id lookups")

    if changed:
        APP.write_text(app, encoding="utf-8")
    print("lazy catalog patch: done")
    return 0


if __name__ == "__main__":
    sys.exit(main())
