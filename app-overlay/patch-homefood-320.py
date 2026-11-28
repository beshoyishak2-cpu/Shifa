import io
def rd(p): return io.open(p, encoding='utf-8').read()
def wr(p, s): io.open(p, 'w', encoding='utf-8').write(s)
def rep(s, old, new, n=1):
    assert s.count(old) == n, ('anchor', old[:70], s.count(old))
    return s.replace(old, new)

s = rd('src/App.tsx')
# types + helpers
s = rep(s, "type Service = 'all'|'restaurant'|", "type Service = 'all'|'home_kitchen'|'restaurant'|")
s = rep(s, "category:string;imageUrl?:string;available:boolean};", "category:string;imageUrl?:string;available:boolean;leadTime?:number};")
s = rep(s, "pharmacy:{label:'صيدليات',icon:'💊'}};", "pharmacy:{label:'صيدليات',icon:'💊'},home_kitchen:{label:'أكل بيتي',icon:'🍲'}};\nconst leadLabel=(m:number)=>m>=1440&&m%1440===0?(m/1440===1?'يوم':m/1440===2?'يومين':(m/1440)+' أيام'):m>=60&&m%60===0?(m===60?'ساعة':m===120?'ساعتين':(m/60)+' ساعات'):m+' دقيقة';")
# load products (with fallback if the new column is not in the database yet)
old = "const {data:productRows,error:productError}=await supabase!.from('products').select('id,merchant_id,name,description,price,unit,emoji,category_id,image_url,is_available').in('merchant_id',ids).order('name');"
new = "let prRes:any=await supabase!.from('products').select('id,merchant_id,name,description,price,unit,emoji,category_id,image_url,is_available,lead_time_minutes').in('merchant_id',ids).order('name');if(prRes.error)prRes=await supabase!.from('products').select('id,merchant_id,name,description,price,unit,emoji,category_id,image_url,is_available').in('merchant_id',ids).order('name');const productRows:any[]|null=prRes.data,productError=prRes.error;"
s = rep(s, old, new)
s = rep(s, "imageUrl:p.image_url||undefined,available:Boolean(p.is_available)}));setProducts(mapped);", "imageUrl:p.image_url||undefined,available:Boolean(p.is_available),leadTime:Number(p.lead_time_minutes||0)||undefined}));setProducts(mapped);")
# home tile
# category grid: always show all 8 tiles (no collapse, no 'all' tile; tapping the active tile clears the filter)
a = s.index("{([{id:'all',label:'الكل',icon:'all'}")
b = s.index(".map(x=><button key={x.id} data-service={x.id}", a)
newlist = "{([{id:'restaurant',label:'مطاعم',icon:'restaurant'},{id:'home_kitchen',label:'أكل بيتي',icon:'home_kitchen'},{id:'grocery',label:'بقالة',icon:'grocery'},{id:'vegetables',label:'خضار',icon:'vegetables'},{id:'errand',label:'مشاوير',icon:'scooter'},{id:'cafe',label:'كافيهات',icon:'cafe'},{id:'pharmacy',label:'صيدليات',icon:'pharmacy'},{id:'doctors',label:'الأطباء',icon:'doctor'}] as {id:Service;label:string;icon:string}[])"
s = s[:a] + newlist + s[b:]
s = rep(s, "<button className=\"link-more\" onClick={()=>setAllCats(v=>!v)}>{allCats?'أقل':'عرض كل'}</button>", "")
s = rep(s, "onClick={()=>{setService(x.id);setSelectedStore(null);if(x.id==='errand')", "onClick={()=>{setService(service===x.id?'all':x.id);setSelectedStore(null);if(x.id==='errand')")
s = rep(s, "x.icon==='pharmacy'?<Pill size={22}/>:", "x.icon==='home_kitchen'?<Home size={22}/>:x.icon==='pharmacy'?<Pill size={22}/>:")
# store card badge + lead
chip = "<span>{money(s.fee)} توصيل</span>{s.type==='home_kitchen'&&<span className=\"home-badge\">بيتي</span>}{s.type==='home_kitchen'&&(()=>{const l=products.filter(p=>p.storeId===s.id&&p.available&&p.leadTime).map(p=>p.leadTime as number);return l.length?<span>⏱ من {leadLabel(Math.min(...l))}</span>:null})()}</div>"
s = rep(s, "<span>{money(s.fee)} توصيل</span></div>", chip, 2)
# product card + cart lead time
s = rep(s, "<h3>{p.name}</h3><p>{p.description}</p>", "<h3>{p.name}</h3><p>{p.description}</p>{p.leadTime?<small className=\"lead-chip\">⏱ يجهز خلال {leadLabel(p.leadTime)}</small>:null}", 2)
s = rep(s, "<small>{money(p.price)} / {p.unit}</small>", "<small>{money(p.price)} / {p.unit}</small>{p.leadTime?<small className=\"lead-chip\">⏱ يجهز خلال {leadLabel(p.leadTime)}</small>:null}")
# merchant add-dish form
s = rep(s, "{name:'',price:'',unit:'قطعة',category:'عام'}", "{name:'',price:'',unit:'قطعة',category:'عام',lead:'',leadUnit:'60'}", 3)
s = rep(s, ",emoji:'📦',is_available:true});if(error){notify('تعذر إضافة المنتج. '", ",emoji:'📦',is_available:true,...(Number(newProduct.lead)>0?{lead_time_minutes:Math.round(Number(newProduct.lead)*Number(newProduct.leadUnit))}:{})});if(error){notify('تعذر إضافة المنتج. '")
old = "const {data,error:loadError}=await supabase.from('products').select('id,merchant_id,name,description,price,unit,emoji,category_id,image_url,is_available').in('merchant_id',merchantIds).order('name');"
new = "let ldRes:any=await supabase.from('products').select('id,merchant_id,name,description,price,unit,emoji,category_id,image_url,is_available,lead_time_minutes').in('merchant_id',merchantIds).order('name');if(ldRes.error)ldRes=await supabase.from('products').select('id,merchant_id,name,description,price,unit,emoji,category_id,image_url,is_available').in('merchant_id',merchantIds).order('name');const data=ldRes.data,loadError=ldRes.error;"
s = rep(s, old, new)
s = rep(s, "category:p.category_id||'عام',available:Boolean(p.is_available)})));setNewProduct(", "category:p.category_id||'عام',available:Boolean(p.is_available),leadTime:Number(p.lead_time_minutes||0)||undefined})));setNewProduct(")
form = "<label>الوحدة<input value={newProduct.unit} onChange={e=>setNewProduct({...newProduct,unit:e.target.value})}/></label>"
extra = form + "{stores.find(x=>x.id===merchantIds[0])?.type==='home_kitchen'&&<><label>وقت التجهيز المسبق لهذا الطبق (اختياري)<input type=\"number\" min=\"0\" value={newProduct.lead} onChange={e=>setNewProduct({...newProduct,lead:e.target.value})}/></label><label>وحدة الوقت<select value={newProduct.leadUnit} onChange={e=>setNewProduct({...newProduct,leadUnit:e.target.value})}><option value=\"1\">دقيقة</option><option value=\"60\">ساعة</option><option value=\"1440\">يوم</option></select></label></>}"
s = rep(s, form, extra)
s = rep(s, "<option value=\"pharmacy\">صيدلية</option></select></label><label>الهاتف", "<option value=\"pharmacy\">صيدلية</option><option value=\"home_kitchen\">مطبخ منزلي</option></select></label><label>الهاتف")
# admin: view as customer + way back
s = rep(s, "const [allCats,setAllCats]=useState(false);", "const [allCats,setAllCats]=useState(false);const [adminPreview,setAdminPreview]=useState(false);")
s = rep(s, "const chooseRole=", "useEffect(()=>{const h=()=>{setAdminPreview(true);setRole('customer');setTab('home');setTabHistory([]);setSelectedStore(null);setModal('')};window.addEventListener('saree3:preview-customer',h);return()=>window.removeEventListener('saree3:preview-customer',h);},[]);\n const exitPreview=()=>{setAdminPreview(false);setRole('admin');setTab('overview');setTabHistory([]);setSelectedStore(null);setModal('')};\n const chooseRole=")
s = rep(s, "<SareePullToRefresh/><SareeSplash/><LocationSystem/>", "{adminPreview&&<button className=\"admin-return\" onClick={exitPreview}>↩ الرجوع للإدارة</button>}<SareePullToRefresh/><SareeSplash/><LocationSystem/>")
s = rep(s, "<h1>لوحة إدارة سريع</h1>", "<h1>لوحة إدارة سريع</h1><button className=\"primary\" onClick={()=>window.dispatchEvent(new Event('saree3:preview-customer'))}>👁 عرض كتطبيق العميل</button>")
# login entry: header on every screen + profile page (home hides the hamburger menu)
s = rep(s, '<div className="head-actions"><button className="icon-btn" aria-label="الإشعارات"', '<div className="head-actions">{backendReady&&!signedInPhone&&<button className="head-login" onClick={()=>setModal(\'login\')}>تسجيل الدخول</button>}<button className="icon-btn" aria-label="الإشعارات"')
s = rep(s, "{signedInPhone?'مسجل كـ: عميل':'غير مسجل الدخول'}</p></div></div>", "{signedInPhone?'مسجل كـ: عميل':'غير مسجل الدخول'}</p>{backendReady&&!signedInPhone&&<button className=\"head-login\" onClick={()=>setModal('login')}>تسجيل الدخول / حساب جديد</button>}</div></div>")
# nicer login sheet (same auth logic)
s = rep(s, '<div className="saree-login-brand">سريع<span>.</span></div>\n <h2>أهلاً بيك</h2>', '<div className="saree-login-hero"><div className="saree-login-brand">سريع<span>.</span></div><img src="/brand/saree-hero-art.png" alt="" width="340" height="313"/><div className="saree-login-perks"><span>✓ دفع عند الاستلام</span><span>✓ توصيل سريع في ملوى</span></div></div>\n <h2>{authMode===\'register\'?\'حساب جديد في سريع\':\'أهلاً بيك من تاني\'}</h2>')
s = rep(s, "<Package size={18}/>{authMode==='register'?'لديك حساب؟ سجل الدخول':'مستخدم جديد؟ أنشئ حسابًا'}", "{authMode==='register'?'عندك حساب؟ سجّل دخولك':'مستخدم جديد؟ أنشئ حسابك'}")
s = rep(s, 'placeholder="كلمة المرور (8 أحرف على الأقل)"', 'placeholder="كلمة المرور (8 أحرف+)"')
wr('src/App.tsx', s)

p = rd('src/SareeOperationsPanel.tsx')
p = rep(p, "<option value=\"vegetables\">خضار وفاكهة</option></select>}", "<option value=\"vegetables\">خضار وفاكهة</option><option value=\"home_kitchen\">مطبخ منزلي</option></select>}")
p = rep(p, "{stat(todayOrders.length, 'طلبات اليوم')}", "{stat(todayOrders.length, 'طلبات اليوم')}")
anchor = "            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2,minmax(0,1fr))', gap: 10 }}>\n              {stat(todayOrders.length, 'طلبات اليوم')}"
p = rep(p, anchor, "            <button onClick={() => { setOpen(false); window.dispatchEvent(new Event('saree3:preview-customer')); }} style={{ border: 0, borderRadius: 18, padding: '14px 12px', background: '#6FCB00', color: '#fff', fontWeight: 800, fontSize: 15 }}>👁 عرض كتطبيق العميل</button>\n" + anchor)
p = rep(p, "  async function setMerchantActive(", "  async function setMerchantCommission(id: string) {\n    if (!db) return; const el = document.getElementById('cm-' + id) as HTMLInputElement | null; const v = Number(el?.value);\n    if (!el || !isFinite(v) || v < 0 || v > 100) { say('اكتب نسبة عمولة من 0 إلى 100.'); return; }\n    const { error } = await db.from('merchants').update({ commission_percent: v }).eq('id', id);\n    if (error) throw error; await load(); say('تم حفظ العمولة.');\n  }\n  async function setMerchantActive(")
p = rep(p, "<span>الحالة: {m.is_active ? 'نشط' : 'متوقف'}</span>", "<span>الحالة: {m.is_active ? 'نشط' : 'متوقف'}{m.service_type === 'home_kitchen' ? ' · مطبخ منزلي' : ''}</span><label style={{display:'flex',gap:6,alignItems:'center',fontSize:13}}>عمولة هذا المتجر %<input id={'cm-' + m.id} type=\"number\" min=\"0\" max=\"100\" defaultValue={m.commission_percent} style={{...styles.input, width: 80}}/>{btn('حفظ', () => void run(() => setMerchantCommission(m.id)), true)}</label>")
i = p.index('<option value="vegetables">', p.index("appForm.application_type === 'merchant' &&"))
assert 'home_kitchen' in p
wr('src/SareeOperationsPanel.tsx', p)

c = rd('src/style.css')
c += """
#root .service[data-service=home_kitchen]{background:#FF7A1A;color:#fff}
#root .home-badge{background:#FFF1E0;color:#C25A00;border-radius:8px;padding:1px 7px;font-weight:800;font-size:11px}
#root .lead-chip{display:inline-block;color:#C25A00;font-weight:700;font-size:11.5px;margin-top:2px}
#root .saree-promo-chips{flex-direction:row;flex-wrap:nowrap;gap:5px}
#root .saree-promo-chips span{font-size:10.5px;padding:6px 8px;gap:4px;white-space:nowrap}
#root .saree-promo-chips span svg{width:9px;height:9px}
#root .saree-promo-art{flex-basis:36%;width:36%}
#root .head-login{border:0;border-radius:999px;background:#6FCB00;color:#fff;font-weight:800;font-size:12.5px;padding:8px 14px;margin-inline-end:6px}
#root .saree-login,.saree-login{overflow:hidden;padding:0 0 18px !important;border-radius:28px !important;text-align:center}
.saree-login .saree-login-hero{background:linear-gradient(160deg,#6FCB00,#A8E02A);padding:16px 14px 14px;display:grid;justify-items:center;gap:6px;color:#fff;border-radius:0 0 34px 34px;margin-bottom:14px}
.saree-login .saree-login-hero .saree-login-brand{font-size:34px !important;font-weight:900;color:#fff !important;margin:0 !important}
.saree-login .saree-login-hero .saree-login-brand span{color:#141B0D !important}
.saree-login .saree-login-hero img{width:calc(100% - 28px) !important;height:168px !important;object-fit:contain;border-radius:24px;background:#F1FAD3;padding:8px;box-shadow:0 6px 16px #3E7A0044;margin:2px 0 4px}
.saree-login .saree-login-perks{display:flex;gap:6px;flex-wrap:wrap;justify-content:center}
.saree-login .saree-login-perks span{background:#ffffff38;color:#fff;font-weight:800;font-size:11.5px;border-radius:999px;padding:5px 10px}
.saree-login h2{font-size:22px !important;font-weight:900 !important;margin:4px 16px 2px !important;color:#141B0D !important}
.saree-login .saree-login-sub{margin:0 22px 12px !important;font-size:13px !important;color:#5b6650 !important}
.saree-login .saree-login-field{margin:0 18px 10px !important;min-height:54px;border-radius:16px !important;border:1.5px solid #E3E8DA !important;background:#F7F9F2 !important;display:flex !important;flex-direction:row !important;align-items:center !important;gap:8px;padding:0 12px !important}
.saree-login .saree-login-field input{font-size:16px !important;min-height:50px;background:transparent !important;border:0 !important;flex:1;text-align:right}
.saree-login .saree-login-field:focus-within{border-color:#6FCB00 !important;background:#fff !important}
.saree-login .saree-login-submit{display:block;width:calc(100% - 36px) !important;margin:6px 18px 4px !important;min-height:54px;border-radius:18px !important;background:#6FCB00 !important;color:#fff !important;font-size:17px !important;font-weight:900 !important;box-shadow:0 6px 16px #6FCB0055}
.saree-login .saree-login-alt{display:block;width:calc(100% - 36px) !important;margin:0 18px !important;min-height:48px;border-radius:16px !important;border:1.5px solid #6FCB00 !important;background:#fff !important;color:#3E7A00 !important;font-weight:800 !important}
.saree-login .saree-login-or{margin:10px 18px !important}
.saree-login .saree-login-terms{margin:12px 18px 0 !important;font-size:11.5px !important}
.saree-login .saree-login-close{z-index:2;background:#ffffffd9 !important}
#root .admin-return{position:fixed;left:12px;bottom:86px;z-index:9998;border:0;border-radius:22px;padding:11px 16px;background:#141B0D;color:#fff;font-weight:800;font-size:13px;box-shadow:0 4px 14px #0004}
"""
wr('src/style.css', c)
print('patch-homefood-320 applied ok')