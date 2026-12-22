#!/usr/bin/env python3
"""Sari3 patch (phase 1 of the expansion plan): read the admin reports per center.

Orders now carry a city (filled by create_shifa_order from the address, defaulting
to ملوي). This adds a center filter to the admin overview: «كل المراكز» plus one
chip per active city, which filters the numbers and the report rows.
Nothing else on the screen changes. Idempotent.
"""
import pathlib
import sys

APP = pathlib.Path.cwd() / "src" / "App.tsx"

STATE_ANCHOR = "const [archivedProducts,setArchivedProducts]=useState<Product[]>([]);"
STATE = ("const [repCity,setRepCity]=useState('all');\n"
         "const [sareeCities,setSareeCities]=useState<{name:string;is_active:boolean;is_default:boolean}[]>([]);\n")

EFFECT_ANCHOR = "const sareeMapRow=(p:any):Product=>"
EFFECT = ("useEffect(()=>{if(!backendReady||!supabase)return;const sb=supabase;let live=true;"
          "void (async()=>{const r:any=await sb.from('saree_cities').select('name,is_active,is_default').order('sort_order');"
          "if(live&&!r.error&&Array.isArray(r.data))setSareeCities(r.data)})();return()=>{live=false}},[backendReady]);\n")

OLD = ("{role==='admin'&&tab==='overview'&&(()=>{const O=s3arr<Order>(orders),S=s3arr<any>(stores),P=s3arr<any>(products);"
       "return <SareeSection name=\"لوحة إدارة سريع\"><h1>لوحة إدارة سريع</h1>")
NEW = ("{role==='admin'&&tab==='overview'&&(()=>{const Oall=s3arr<Order>(orders),S=s3arr<any>(stores),P=s3arr<any>(products);"
       "const O=repCity==='all'?Oall:Oall.filter(o=>String((o as any).city||'ملوى')===repCity);"
       "return <SareeSection name=\"لوحة إدارة سريع\"><h1>لوحة إدارة سريع</h1>"
       "<div style={{display:'flex',gap:6,flexWrap:'wrap',margin:'2px 0 10px'}}>"
       "<button type=\"button\" onClick={()=>setRepCity('all')} style={{border:'1px solid '+(repCity==='all'?'#EF8843':'#dfe3e1'),background:repCity==='all'?'#FFF1E6':'#fff',color:repCity==='all'?'#B85C1C':'#41514b',borderRadius:999,padding:'6px 12px',fontWeight:800,fontFamily:'inherit',fontSize:12}}>كل المراكز</button>"
       "{[...sareeCities].filter(c=>c.is_active||c.is_default).map(c=>"
       "<button key={c.name} type=\"button\" onClick={()=>setRepCity(c.name)} style={{border:'1px solid '+(repCity===c.name?'#EF8843':'#dfe3e1'),background:repCity===c.name?'#FFF1E6':'#fff',color:repCity===c.name?'#B85C1C':'#41514b',borderRadius:999,padding:'6px 12px',fontWeight:800,fontFamily:'inherit',fontSize:12}}>{c.name}</button>)}"
       "</div>")


def main() -> int:
    if not APP.is_file():
        print("run this from the repository root (src/App.tsx not found)")
        return 2
    app = APP.read_text(encoding="utf-8")
    changed = False

    if "sareeCities" not in app:
        i = app.find(STATE_ANCHOR)
        if i < 0:
            print("anchor not found: state")
            return 1
        app = app[:i] + STATE + app[i:]
        i = app.find(EFFECT_ANCHOR)
        if i < 0:
            print("anchor not found: mapper")
            return 1
        app = app[:i] + EFFECT + app[i:]
        changed = True
        print("state + loader added")

    if OLD in app:
        app = app.replace(OLD, NEW, 1)
        changed = True
        print("reports filter added")
    elif "كل المراكز" not in app:
        print("anchor not found: admin overview")
        return 1

    if changed:
        APP.write_text(app, encoding="utf-8")
    print("reports-by-center patch: done")
    return 0


if __name__ == "__main__":
    sys.exit(main())
