#!/usr/bin/env python3
"""Sari3 patch: no more silent 1000-row product cap.

PostgREST/Supabase returns at most 1000 rows per request. The catalog used to be
fetched with a single request per column set, so once a shop grew past that the
rest of its products simply vanished from the app — no error, no warning.

This patch pages every product read (the customer catalog, the merchant's own
menu, the offers index) in 1000-row pages until the server returns a short page,
so every row arrives. Ordering stays by name (with id as a stable tiebreaker) so
the menu order on screen does not change. Idempotent: running it twice changes
nothing.
"""
import pathlib
import sys

ROOT = pathlib.Path.cwd()
APP = ROOT / "src" / "App.tsx"
OFFERS = ROOT / "src" / "SareeOffers.tsx"

ANCHOR_EFFECT = "useEffect(()=>{if(!backendReady||!supabase)return;let alive=true;let ok=true;if(refreshTick===0){setCatalogLoading(true)"

HELPER = (
    "const S3P_FULL='id,merchant_id,name,description,price,unit,emoji,category_id,image_url,is_available,"
    "lead_time_minutes,badge,badge_starts_on,badge_ends_on,compare_at_price,offer_ends_at';\n"
    "const S3P_MID='id,merchant_id,name,description,price,unit,emoji,category_id,image_url,is_available,lead_time_minutes';\n"
    "const S3P_MIN='id,merchant_id,name,description,price,unit,emoji,category_id,image_url,is_available';\n"
    "/* كل قراءة أصناف بتيجي على صفحات ١٠٠٠ صف — السيرفر بيرجع ١٠٠٠ كحد أقصى في الطلب، فمن غير التقسيم "
    "أصناف المتجر كانت بتختفي من غير أي رسالة. */\n"
    "const sareeLoadAllProducts=async(cols:string,filt:(q:any)=>any)=>{"
    "const out:any[]=[];const PAGE=1000;let firstErr:any=null;"
    "for(let i=0;i<500;i++){"
    "const r:any=await filt(supabase!.from('products').select(cols)).order('name').order('id').range(i*PAGE,i*PAGE+PAGE-1);"
    "if(r.error){if(i===0)firstErr=r.error;break;}"
    "const rows:any[]=r.data||[];out.push(...rows);if(rows.length<PAGE)break;}"
    "return {data:out,error:firstErr};};\n"
)

C1_OLD = ("let prRes0:any=scopeIds.length?await supabase!.from('products').select('id,merchant_id,name,description,"
          "price,unit,emoji,category_id,image_url,is_available,lead_time_minutes,badge,badge_starts_on,badge_ends_on,"
          "compare_at_price,offer_ends_at').in('merchant_id',scopeIds).order('name'):{data:[],error:null};")
C1_NEW = ("let prRes0:any=scopeIds.length?await sareeLoadAllProducts(S3P_FULL,(q:any)=>q.in('merchant_id',scopeIds))"
          ":{data:[],error:null};")

C2_OLD = ("let prRes:any=prRes0;if(prRes.error)prRes=await supabase!.from('products').select('id,merchant_id,name,"
          "description,price,unit,emoji,category_id,image_url,is_available,lead_time_minutes').in('merchant_id',ids)"
          ".order('name');if(prRes.error)prRes=await supabase!.from('products').select('id,merchant_id,name,"
          "description,price,unit,emoji,category_id,image_url,is_available').in('merchant_id',ids).order('name');")
C2_NEW = ("let prRes:any=prRes0;if(prRes.error)prRes=await sareeLoadAllProducts(S3P_MID,(q:any)=>q.in('merchant_id',ids));"
          "if(prRes.error)prRes=await sareeLoadAllProducts(S3P_MIN,(q:any)=>q.in('merchant_id',ids));")

M_OLD = ("let r:any=await supabase!.from('products').select('id,merchant_id,name,description,price,unit,emoji,category_id,"
         "image_url,is_available,lead_time_minutes,badge,badge_starts_on,badge_ends_on,compare_at_price,offer_ends_at')"
         ".in('merchant_id',merchantIds).order('name');if(r.error)r=await supabase!.from('products').select('id,"
         "merchant_id,name,description,price,unit,emoji,category_id,image_url,is_available,lead_time_minutes')"
         ".in('merchant_id',merchantIds).order('name');")
M_NEW = ("let r:any=await sareeLoadAllProducts(S3P_FULL,(q:any)=>q.in('merchant_id',merchantIds));"
         "if(r.error)r=await sareeLoadAllProducts(S3P_MID,(q:any)=>q.in('merchant_id',merchantIds));")

O_OLD = ("const { data, error } = await supabase!.from('products').select('id,compare_at_price')"
         ".not('compare_at_price', 'is', null).limit(1000);")
O_NEW = ("const rows: any[] = []; let error: any = null;"
         "for (let i = 0; i < 500; i++) {"
         "const r: any = await supabase!.from('products').select('id,compare_at_price')"
         ".not('compare_at_price', 'is', null).order('id').range(i * 1000, i * 1000 + 999);"
         "if (r.error) { error = r.error; break; }"
         "const chunk: any[] = r.data || []; rows.push(...chunk); if (chunk.length < 1000) break; }"
         "const data = error ? null : rows;")


def main() -> int:
    if not APP.is_file() or not OFFERS.is_file():
        print("run this from the repository root (src/App.tsx / src/SareeOffers.tsx not found)")
        return 2

    app = APP.read_text(encoding="utf-8")
    changed = False

    if "sareeLoadAllProducts" not in app:
        i = app.find(ANCHOR_EFFECT)
        if i < 0:
            print("anchor not found: catalog effect")
            return 1
        app = app[:i] + HELPER + app[i:]
        changed = True

    for old, new, label in ((C1_OLD, C1_NEW, "catalog page 1"),
                            (C2_OLD, C2_NEW, "catalog fallbacks"),
                            (M_OLD, M_NEW, "merchant menu")):
        if old in app:
            app = app.replace(old, new, 1)
            changed = True
            print("paged:", label)
        elif new not in app:
            print("anchor not found:", label)
            return 1

    if changed:
        APP.write_text(app, encoding="utf-8")

    off = OFFERS.read_text(encoding="utf-8")
    if O_OLD in off:
        off = off.replace(O_OLD, O_NEW, 1)
        OFFERS.write_text(off, encoding="utf-8")
        print("paged: offers index")
    elif O_NEW not in off:
        print("anchor not found: offers index")
        return 1

    print("catalog paging patch: done")
    return 0


if __name__ == "__main__":
    sys.exit(main())
