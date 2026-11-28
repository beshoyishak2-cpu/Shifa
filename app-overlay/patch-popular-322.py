import io
def rd(p): return io.open(p, encoding='utf-8').read()
def wr(p, s): io.open(p, 'w', encoding='utf-8').write(s)
def rep(s, old, new, n=1):
    assert s.count(old) == n, ('anchor', old[:70], s.count(old))
    return s.replace(old, new)

s = rd('src/App.tsx')
s = rep(s, "const isClosed=(id:string)=>stores.find(x=>x.id===id)?.open===false;",
"const isClosed=(id:string)=>stores.find(x=>x.id===id)?.open===false;const [topCounts,setTopCounts]=useState<{id:string;n:number}[]>([]);useEffect(()=>{if(!backendReady||!supabase||!signedInPhone){setTopCounts([]);return;}let live=true;void supabase.rpc('saree_top_products',{p_limit:20}).then(({data,error}:any)=>{if(live&&!error&&Array.isArray(data))setTopCounts(data.map((r:any)=>({id:String(r.product_id),n:Number(r.orders_count||0)})))},()=>{});return()=>{live=false}},[signedInPhone,stores.length]);const popularItems=(()=>{const okP=(p:Product)=>p.available&&stores.find(x=>x.id===p.storeId)?.open===true;const out:{p:Product;n:number}[]=[];for(const t of topCounts){const p=products.find(x=>x.id===t.id);if(p&&okP(p)&&!out.some(o=>o.p.id===p.id))out.push({p,n:t.n});}if(out.length<4){const rest=products.filter(p=>okP(p)&&!out.some(o=>o.p.id===p.id)).sort((a,b)=>Number(Boolean(stores.find(x=>x.id===b.storeId)?.featured))-Number(Boolean(stores.find(x=>x.id===a.storeId)?.featured)));for(const p of rest){if(out.length>=6)break;out.push({p,n:0});}}return out.slice(0,10)})();")
card = """{service==='all'&&popularItems.length>0&&<section className="popular-sec"><div className="section-title"><div><h2>الأكثر طلباً 🔥</h2></div></div><div className="popular-row">{popularItems.map(({p,n})=>{const st=stores.find(x=>x.id===p.storeId);return <button className="popular-card" key={p.id} onClick={()=>{setProductCategory('all');setSelectedStore(p.storeId)}}><div className="popular-img">{p.imageUrl?<img src={p.imageUrl} alt={p.name} loading="lazy" decoding="async"/>:<span style={{fontSize:(p.emoji||'').length>3?15:44,fontWeight:800,color:'#3E7A00'}}>{(p.emoji||'').length>3?p.name.slice(0,1):p.emoji}</span>}{n>0&&<i className="popular-badge">🔥 {n} طلب</i>}</div><div className="popular-store"><span className="popular-logo">{st?.image?<img src={st.image} alt="" loading="lazy"/>:<span>{(st?.icon||'').length>3?(st?.name||'').slice(0,1):st?.icon}</span>}</span><small>{st?.name}</small></div><b className="popular-name">{p.name}</b><span className="popular-price">{money(p.price)}</span></button>})}</div></section>}"""
s = rep(s, ":<><div className=\"section-title\"><div><h2>{service==='all'?'الأقرب إليك'", ":<>"+card+"<div className=\"section-title\"><div><h2>{service==='all'?'الأقرب إليك'")
s = rep(s, '<div className="brand"><b>سريع<span className="brand-dot">.</span></b>', '<div className="brand"><span className="brand-lock" role="img" aria-label="سريع"><i className="bl-art"></i><i className="bl-word"></i></span>')
wr('src/App.tsx', s)

c = rd('src/style.css')
c += """
/* popular-322 */
#root header .brand{display:flex;flex-direction:column;align-items:flex-start;justify-content:center;gap:2px;flex:none;min-height:44px}
#root header .brand-lock{display:flex;align-items:center;gap:7px;direction:rtl}
#root header .bl-art{display:block;width:51px;height:40px;background:url(/brand/sari3-lockup-white.png) -4.1px -8.3px/59.4px 81.3px no-repeat}
#root header .bl-word{display:block;width:67px;height:26px;background:url(/brand/sari3-lockup-white.png) -7.3px -82.1px/82.8px 113.3px no-repeat}
#root header .brand small{font-size:10.5px;line-height:1.2;margin:0;white-space:nowrap;padding-right:2px}
#root header .head-actions{gap:6px}
#root .popular-row{display:flex;gap:10px;overflow-x:auto;padding:2px 2px 10px;scroll-snap-type:x proximity;-webkit-overflow-scrolling:touch;scrollbar-width:none}
#root .popular-row::-webkit-scrollbar{display:none}
#root .popular-card{flex:0 0 150px;scroll-snap-align:start;background:#fff;border:1px solid #E8EDE4;border-radius:16px;padding:8px;display:flex;flex-direction:column;gap:6px;text-align:right;color:#1b2a12;box-shadow:0 2px 8px #0000000a}
#root .popular-img{position:relative;height:104px;border-radius:12px;background:#F1F5EC;display:grid;place-items:center;font-size:44px;overflow:hidden}
#root .popular-img img{width:100%;height:100%;object-fit:cover;display:block}
#root .popular-badge{position:absolute;top:6px;right:6px;background:#fff;color:#C62828;font-style:normal;font-weight:800;font-size:10px;border-radius:10px;padding:2px 7px}
#root .popular-store{display:flex;align-items:center;gap:6px;min-width:0}
#root .popular-logo{width:20px;height:20px;border-radius:50%;background:#F1F5EC;display:grid;place-items:center;font-size:11px;overflow:hidden;flex:none}
#root .popular-logo img{width:100%;height:100%;object-fit:cover}
#root .popular-store small{font-size:10px;color:#6b7a60;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#root .popular-name{font-size:13px;line-height:1.35;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;min-height:35px}
#root .popular-price{color:#3E7A00;font-weight:800;font-size:13px}
"""
wr('src/style.css', c)
print('patch-popular-322 applied ok')
