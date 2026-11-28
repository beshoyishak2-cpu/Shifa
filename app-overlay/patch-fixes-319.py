import io
def rd(p): return io.open(p, encoding='utf-8').read()
def wr(p, s): io.open(p, 'w', encoding='utf-8').write(s)
def rep(s, old, new):
    assert s.count(old) == 1, ('anchor', old[:70], s.count(old))
    return s.replace(old, new)

# ---- App: one back handler for the whole app (panels first, then history, then double-tap to exit) ----
s = rd('src/App.tsx')
a = s.index(" useEffect(()=>{if(!isNativeApp())return;let active=true;let handle:{remove:()=>Promise<void>}|undefined;CapacitorApp.addListener('backButton'")
b = s.index("\n", a)
new = (" const backRef=useRef<()=>void>(()=>{});"
 "backRef.current=()=>{const det={handled:false};try{window.dispatchEvent(new CustomEvent('saree3:back',{detail:det}))}catch{}if(det.handled)return;"
 "const loc=document.querySelector('.s3-loc-overlay .s3-loc-close') as HTMLElement|null;if(loc){loc.click();return;}"
 "if(modal||selectedStore||tabHistory.length||tab!==(role==='customer'?'home':'overview')){goBack();return;}"
 "const now=Date.now();if(now-((window as any).__sareeBackAt||0)<2000){void CapacitorApp.exitApp();return;}"
 "(window as any).__sareeBackAt=now;notify('اضغط رجوع مرة أخرى للخروج');};\n"
 " useEffect(()=>{if(!isNativeApp())return;let active=true;let handle:{remove:()=>Promise<void>}|undefined;"
 "CapacitorApp.addListener('backButton',()=>{backRef.current();}).then(h=>{if(active)handle=h;else void h.remove();}).catch(()=>{});"
 "return()=>{active=false;if(handle)void handle.remove();};},[]);")
s = s[:a] + new + s[b:]
wr('src/App.tsx', s)

# ---- Operations panel: back steps out of admin sub-screens, then closes ----
p = 'src/SareeOperationsPanel.tsx'
s = rd(p)
anchor = "  async function load() {\n    if (!db || !uid) return;"
eff = ("  useEffect(() => { const h = (e: any) => { if (!open || !e?.detail || e.detail.handled) return; if (document.querySelector('#saree-advanced-admin-root section')) return; e.detail.handled = true; "
       "if (tab === 'main') setOpen(false); else setTab(['finance','reports','applications','receipts','settlements','support'].includes(tab) ? 'more' : 'main'); }; "
       "window.addEventListener('saree3:back', h); return () => window.removeEventListener('saree3:back', h); }, [open, tab]);\n")
s = rep(s, anchor, eff + anchor)
wr(p, s)

# ---- Advanced admin: back closes it ----
p = 'src/SareeAdvancedAdmin.tsx'
s = rd(p)
anchor = " const say=(s:string)=>setMsg(s);\n"
eff = " useEffect(()=>{const h=(e:any)=>{if(!opened||!e?.detail||e.detail.handled)return;e.detail.handled=true;setOpened(false);};window.addEventListener('saree3:back',h);return()=>window.removeEventListener('saree3:back',h);},[opened]);\n"
s = rep(s, anchor, anchor + eff)
wr(p, s)


# ---- customer home: remove the duplicate search box (the bottom Search tab stays) ----
s = rd('src/App.tsx')
old = '<div className="search"><Search/><input placeholder="ابحث عن مطعم أو منتج" value={query} onChange={e=>setQuery(e.target.value)}/>{query&&<button onClick={()=>setQuery(\'\')}><X size={18}/></button>}</div>\n<div className="saree-home-promo"'
assert s.count(old) == 1, 'home search anchor'
s = s.replace(old, '<div className="saree-home-promo"')
wr('src/App.tsx', s)

# ---- category tiles: every tile gets its own color; softer selected ring ----
c = rd('src/style.css')
c += """
/* ---- build 319: category colors + soft selected ring ---- */
#root .service[data-service=cafe]{background:#FFB020;color:#fff}
#root .service[data-service=pharmacy]{background:#3B82F6;color:#fff}
#root .service[data-service=doctors]{background:#8B7BFF;color:#fff}
#root .service[data-service=all]{background:#2B3320;color:#fff}
#root .service.active{outline:2px solid #141B0D33;outline-offset:2px;box-shadow:0 4px 12px #141B0D22}
"""
wr('src/style.css', c)
print('patch-fixes-319 applied ok')
