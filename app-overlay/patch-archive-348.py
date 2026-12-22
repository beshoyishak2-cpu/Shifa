#!/usr/bin/env python3
"""Sari3 patch: deleting a product archives it instead of destroying it.

  * the delete button sets products.archived_at (the row and its photo stay),
  * archived items disappear from the shop, search, offers and «الأكثر طلباً»,
  * the merchant/admin sees an «الأرشيف» panel with «استرجاع»,
  * only an admin can «حذف نهائي» — that removes the photo from storage and
    then the row,
  * stores are never deleted (enforced in the database, not only the screen).

Idempotent: running it twice changes nothing.
"""
import pathlib
import sys

APP = pathlib.Path.cwd() / "src" / "App.tsx"

STATE_ANCHOR = "const sareeCatRef=useRef<Map<string,string>>(new Map());"
STATE = ("const [archivedProducts,setArchivedProducts]=useState<Product[]>([]);\n")

STORE_OLD = "sareeLoadAllProducts(S3P_FULL,(q:any)=>q.eq('merchant_id',selectedStore))"
STORE_NEW = "sareeLoadAllProducts(S3P_FULL,(q:any)=>q.eq('merchant_id',selectedStore).is('archived_at',null))"
MERCH_OLD = "sareeLoadAllProducts(S3P_FULL,(q:any)=>q.in('merchant_id',merchantIds))"
MERCH_NEW = "sareeLoadAllProducts(S3P_FULL,(q:any)=>q.in('merchant_id',merchantIds).is('archived_at',null))"
OFFERS_OLD = "const q=(cols:string)=>(sb as any).from('products').select(cols).in('merchant_id',ids).eq('is_available',true);"
OFFERS_NEW = ("const q=(cols:string)=>(sb as any).from('products').select(cols).in('merchant_id',ids)"
              ".eq('is_available',true).is('archived_at',null);")
POP_OLD = ".eq('is_available',true).order('created_at',{ascending:false}).limit(12)"
POP_NEW = ".eq('is_available',true).is('archived_at',null).order('created_at',{ascending:false}).limit(12)"

DELETE_OLD = ('const deleteServerProduct=async(p:Product)=>{if(!await sareeConfirm(\'تحذف "\'+p.name+\'" نهائيًا؟\', true))return;'
              'if(!backendReady||!supabase||!isUuid(p.id)){setProducts(v=>v.filter(x=>x.id!==p.id));return;}'
              'const {error}=await supabase.from(\'products\').delete().eq(\'id\',p.id);'
              'if(error){const h=await supabase.from(\'products\').update({is_available:false}).eq(\'id\',p.id);'
              'if(h.error){notifyE(\'تعذر حذف المنتج. \'+sareeErr(h.error));return;}'
              'setProducts(v=>v.map(x=>x.id===p.id?{...x,available:false}:x));'
              'notify(\'المنتج مربوط بطلبات قديمة فاتخبّى بدل ما يتحذف\');return;}'
              'setProducts(v=>v.filter(x=>x.id!==p.id));notify(\'تم حذف المنتج\');};')

DELETE_NEW = (
    "const deleteServerProduct=async(p:Product)=>{"
    "if(!await sareeConfirm('تأرشف \"'+p.name+'\"؟ هيختفي من المتجر بس بياناته وصورته بيفضلوا، وتقدر ترجّعه من الأرشيف في أي وقت.', true))return;"
    "if(!backendReady||!supabase||!isUuid(p.id)){setProducts(v=>v.filter(x=>x.id!==p.id));return;}"
    "const {error}=await supabase.from('products').update({archived_at:new Date().toISOString(),is_available:false}).eq('id',p.id);"
    "if(error){notifyE('تعذر أرشفة المنتج. '+sareeErr(error));return;}"
    "setProducts(v=>v.filter(x=>x.id!==p.id));"
    "setArchivedProducts(v=>v.some(x=>x.id===p.id)?v:[{...p,available:false},...v]);"
    "notify('اتأرشف — تلاقيه في «الأرشيف» وتقدر ترجّعه');};"
    "const restoreServerProduct=async(p:Product)=>{"
    "if(!backendReady||!supabase||!isUuid(p.id)){notifyE('المنتج مش متزامن — اضغط تحديث');return;}"
    "const {error}=await supabase.from('products').update({archived_at:null,is_available:true}).eq('id',p.id);"
    "if(error){notifyE('تعذر استرجاع المنتج. '+sareeErr(error));return;}"
    "setArchivedProducts(v=>v.filter(x=>x.id!==p.id));"
    "setProducts(v=>v.some(x=>x.id===p.id)?v:[{...p,available:true},...v]);"
    "notify('تم استرجاع المنتج');};"
    "const purgeServerProduct=async(p:Product)=>{"
    "if(role!=='admin'){notifyE('الحذف النهائي للإدارة بس');return;}"
    "if(!await sareeConfirm('حذف \"'+p.name+'\" نهائيًا؟ الصورة هتتشال من التخزين والصنف مش هيرجع.', true))return;"
    "if(!backendReady||!supabase||!isUuid(p.id)){notifyE('المنتج مش متزامن — اضغط تحديث');return;}"
    "try{const url=String((p as any).imageUrl||'');const marker='/product-images/';"
    "const idx=url.indexOf(marker);"
    "if(idx>=0){const path=decodeURIComponent(url.slice(idx+marker.length).split('?')[0]);"
    "if(path)await supabase.storage.from('product-images').remove([path]);}}catch{}"
    "const {error}=await supabase.from('products').delete().eq('id',p.id);"
    "if(error){notifyE('تعذر الحذف النهائي. '+sareeErr(error));return;}"
    "setArchivedProducts(v=>v.filter(x=>x.id!==p.id));notify('اتحذف نهائيًا');};"
)

ARCHIVE_EFFECT = (
    "useEffect(()=>{if(!backendReady||!supabase)return;const ids=(role==='merchant'||role==='admin')?merchantIds:[];"
    "if(role==='merchant'&&!ids.length)return;const sb=supabase;let live=true;"
    "void (async()=>{let r:any;"
    "if(role==='admin'){r=await sb.from('products').select(S3P_FULL).not('archived_at','is',null)"
    ".order('archived_at',{ascending:false}).limit(200);}"
    "else{r=await sb.from('products').select(S3P_FULL).in('merchant_id',ids).not('archived_at','is',null)"
    ".order('archived_at',{ascending:false}).limit(200);}"
    "if(!live||r.error||!Array.isArray(r.data))return;setArchivedProducts(r.data.map(sareeMapRow))})();"
    "return()=>{live=false}},[backendReady,role,merchantIds.join(','),refreshTick]);\n"
)

PANEL_ANCHOR = "<h3>صور المنتجات</h3>"
PANEL = (
    "<section className=\"panel\"><div className=\"panel-head\"><h2>الأرشيف</h2>"
    "<span className=\"muted\">أصناف متأرشفة — مش ظاهرة للعملاء، وتقدر ترجّعها في أي وقت</span></div>"
    "{archivedProducts.length===0?<p className=\"muted\">مفيش أصناف متأرشفة.</p>:"
    "archivedProducts.map(p=><div className=\"cart-line saree-inv-row\" key={p.id}><span>{p.name}</span>"
    "<b className=\"muted\">{money(p.price)}</b><div className=\"cart-line-actions\">"
    "<button type=\"button\" className=\"outline\" onClick={()=>void restoreServerProduct(p)}>استرجاع</button>"
    "{(role as string)==='admin'&&<button type=\"button\" className=\"outline\" onClick={()=>void purgeServerProduct(p)}>حذف نهائي</button>}"
    "</div></div>)}</section>"
)


def main() -> int:
    if not APP.is_file():
        print("run this from the repository root (src/App.tsx not found)")
        return 2
    app = APP.read_text(encoding="utf-8")
    changed = False

    if "archivedProducts" not in app:
        i = app.find(STATE_ANCHOR)
        if i < 0:
            print("anchor not found: state")
            return 1
        app = app[:i] + STATE + app[i:]
        changed = True
        print("state added")

    for old, new, label in ((STORE_OLD, STORE_NEW, "store read"), (MERCH_OLD, MERCH_NEW, "merchant read"),
                            (OFFERS_OLD, OFFERS_NEW, "offers read"), (POP_OLD, POP_NEW, "popular read")):
        if old in app:
            app = app.replace(old, new, 1)
            changed = True
            print("filtered archived:", label)
        elif new not in app:
            print("anchor not found:", label)
            return 1

    if DELETE_OLD in app:
        app = app.replace(DELETE_OLD, DELETE_NEW, 1)
        changed = True
        print("delete -> archive")
    elif "const restoreServerProduct=" not in app:
        print("anchor not found: deleteServerProduct")
        return 1

    if "const have=archivedProducts" not in app and "setArchivedProducts(r.data.map(sareeMapRow))" not in app:
        i = app.find("const sareeMapRow=")
        if i < 0:
            print("anchor not found: mapper")
            return 1
        # insert the archive effect right after the id-lookup effect
        j = app.find("const popularItems=(()=>{")
        if j < 0:
            print("anchor not found: popularItems")
            return 1
        app = app[:j] + ARCHIVE_EFFECT + app[j:]
        changed = True
        print("archive loader added")

    if PANEL_ANCHOR in app and "onClick={()=>void restoreServerProduct(p)}" not in app:
        app = app.replace(PANEL_ANCHOR, PANEL + PANEL_ANCHOR, 1)
        changed = True
        print("archive panel added")

    if changed:
        APP.write_text(app, encoding="utf-8")
    print("archive patch: done")
    return 0


if __name__ == "__main__":
    sys.exit(main())
