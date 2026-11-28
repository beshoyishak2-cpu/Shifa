"""Build 314: match approved home reference (v4), 5-tab nav, no floating pill for customers,
role/logout safety, faster start (splash, fonts)."""
import base64, hashlib, io, re
from pathlib import Path

def rd(p): return io.open(p, encoding='utf-8').read()
def wr(p, s): io.open(p, 'w', encoding='utf-8').write(s)

HAVE_ART = False
_parts = sorted(Path('app-overlay').glob('saree-hero-art.part*.b64'))
_f = Path('app-overlay/saree-hero-art.png.b64')
b64 = ''.join(p.read_text().strip() for p in _parts) if _parts else (_f.read_text().strip() if _f.exists() else '')
if hashlib.sha256(b64.encode()).hexdigest() == '7d2c3bdcc6eb4ca3b74223f3dcb9bff14f9d553e0b73a44cbb3b82fdad3fafc6':
    png = base64.b64decode(b64)
    Path('public/brand').mkdir(parents=True, exist_ok=True)
    Path('public/brand/saree-hero-art.png').write_bytes(png)
    HAVE_ART = True
print('HERO ART', 'applied' if HAVE_ART else 'NOT applied (old illustration kept)')

s = rd('src/App.tsx')
def rep(old, new, label, count=1):
    global s
    assert s.count(old) == count, f'anchor {label}: found {s.count(old)}'
    s = s.replace(old, new)

m = re.search(r"  <button className=\{tab==='errand'\?'active':''\}[^\n]*<Bike size=\{20\}/><span>مشاوير</span></button>\n", s)
assert m, 'nav errand button not found'
new_nav = (
"  <button className={tab==='search'?'active':''} aria-current={tab==='search'?'page':undefined} onClick={()=>{setTab('search');setSelectedStore(null)}}><Search size={20}/><span>البحث</span></button>\n"
"  <button className={tab==='cart'?'active':''} aria-current={tab==='cart'?'page':undefined} onClick={()=>{setTab('cart');setSelectedStore(null)}}><span className=\"nav-cart-wrap\"><ShoppingCart size={20}/>{count>0&&<i className=\"nav-cart-badge saree-nav-count\">{count>99?'99+':count}</i>}</span><span>السلة</span></button>\n")
s = s[:m.start()] + new_nav + s[m.end():]

a = s.index("{role==='customer'&&<button className=\"icon-btn\" aria-label=\"السلة\"")
b = s.index("<button className=\"icon-btn\" aria-label=\"الإشعارات\"")
s = s[:a] + s[b:]
rep("<button className=\"icon-btn\" aria-label=\"فتح القائمة\" onClick={()=>setModal('menu')}><Menu/></button>",
    "{!(role==='customer'&&tab==='home'&&!selectedStore)&&<button className=\"icon-btn\" aria-label=\"فتح القائمة\" onClick={()=>setModal('menu')}><Menu/></button>}", 'menu')
rep("<small>الوصول إلى: ملوى</small>", "<small>التوصيل إلى: ملوى</small>", 'subtitle')

SEARCH = ' <div className="search"><Search/><input placeholder="ابحث عن مطعم أو منتج" value={query} onChange={e=>setQuery(e.target.value)}/>{query&&<button onClick={()=>setQuery(\'\')}><X size={18}/></button>}</div>\n'
rep(SEARCH, '', 'search-old')
PROMO = '<div className="saree-home-promo" role="button"'
rep(PROMO, SEARCH.strip() + '\n' + PROMO, 'promo-anchor')
if HAVE_ART: rep('<img src="/brand/saree-hero-illustration.svg" alt="" loading="eager"/>', '<img src="/brand/saree-hero-art.png" alt="" width="340" height="313" loading="eager" decoding="async"/>', 'hero-img')
m = re.search(r'<div className="saree-repeat-row">.*?</button></div>\n', s)
assert m, 'repeat row not found'
s = s[:m.start()] + s[m.end():]

rep("['restaurant','vegetables','grocery','errand']", "['restaurant','grocery','vegetables','errand']", 'tile-order', count=3)
rep("{id:'grocery',label:'سوبر ماركت',icon:'grocery'}", "{id:'grocery',label:'بقالة',icon:'grocery'}", 'lbl-grocery')
rep("{id:'vegetables',label:'خضار وفاكهة',icon:'vegetables'}", "{id:'vegetables',label:'خضار',icon:'vegetables'}", 'lbl-veg')
rep("{id:'errand',label:'مشوار خاص',icon:'scooter'}", "{id:'errand',label:'مشاوير',icon:'scooter'}", 'lbl-errand')

rep("reduce?650:2350", "reduce?400:1100", 'splash')

rep("if(!session?.user.id){setMerchantIds([]);", "if(!session?.user.id){setRole('customer');setTab('home');setMerchantIds([]);", 'hydrate-reset')
rep("onClick={async()=>{if(backendReady)await supabase?.auth.signOut();",
    "onClick={async()=>{if(!window.confirm('هتخرج من حسابك وتحتاج رقمك وباسوردك للدخول تاني. تكمل؟'))return;if(backendReady)await supabase?.auth.signOut();", 'logout-confirm', count=2)
rep("<p>{customer.phone||'بدون رقم'} · ملوى</p></div></div>",
    "<p>{customer.phone||'بدون رقم'} · ملوى</p><p className=\"saree-role-label\">{signedInPhone?'مسجل كـ: عميل':'غير مسجل الدخول'}</p></div></div>", 'role-label')
rep("[authPhone,setAuthPhone]=useState('')",
    "[authPhone,setAuthPhone]=useState(()=>{try{return localStorage.getItem('saree3:last-phone')||''}catch{return ''}})", 'last-phone')
rep(" const chooseRole=", " useEffect(()=>{try{if(authPhone)localStorage.setItem('saree3:last-phone',authPhone)}catch{}},[authPhone]);\n const chooseRole=", 'save-phone')
rep("<div className=\"saree-profile-card\"><button className=\"saree-menu-row\" onClick={()=>setTab('support')}>",
    "<div className=\"saree-profile-card\"><button className=\"saree-menu-row\" onClick={()=>window.dispatchEvent(new Event('saree3:open-ops'))}><span className=\"saree-menu-ico\"><Settings size={18}/></span><b>خدمات الحساب</b><ChevronLeft size={17} className=\"saree-menu-chev\"/></button><button className=\"saree-menu-row\" onClick={()=>setTab('support')}>", 'ops-row')
wr('src/App.tsx', s)

p = rd('src/SareeOperationsPanel.tsx')
old = "  const [open, setOpen] = useState(false);\n"
assert p.count(old) == 1, 'panel open state'
p = p.replace(old, old + "  useEffect(() => { const show = () => { setOpen(true); void load(); }; window.addEventListener('saree3:open-ops', show); return () => window.removeEventListener('saree3:open-ops', show); }, []);\n")
old = "{!open ? <button style={styles.trigger} onClick={() => { setOpen(true); void load(); }}>سريع · {role === 'admin' ? 'الإدارة' : role === 'driver' ? 'الكابتن' : 'خدمات الحساب'}</button> :"
assert p.count(old) == 1, 'panel trigger'
p = p.replace(old, "{!open ? (role === 'customer' ? null : <button style={{ ...styles.trigger, maxWidth: 'none', textOverflow: 'clip' }} onClick={() => { setOpen(true); void load(); }}>{role === 'admin' ? 'الإدارة' : 'الكابتن'}</button>) :")
wr('src/SareeOperationsPanel.tsx', p)

c = rd('src/style.css')
c, n = re.subn(r"@import url\('https://fonts\.googleapis\.com/[^']*'\);\n?", '', c)
assert n == 2, f'font imports: {n}'
c += r"""
/* build 314: reference home (v4) */
#root .saree-home-promo{display:flex;flex-direction:row;align-items:center;justify-content:space-between;gap:6px;min-height:0;margin:0 0 18px;padding:20px 18px 20px 12px;border-radius:30px;background:#F1FAD3;box-shadow:none;color:#262B1E}
#root .saree-promo-copy{flex:1 1 0;min-width:0;max-width:none;gap:6px}
#root .saree-promo-eyebrow{font-size:11.5px;font-weight:700;color:#262B1E}
#root .saree-promo-copy>b{font-size:23px;line-height:1.3;font-weight:900;color:#262B1E}
#root .saree-promo-copy>b em{color:#5F9E00}
#root .saree-promo-copy>small{font-size:12.5px;line-height:1.7;color:#262B1E}
#root .saree-promo-chips{display:flex;flex-direction:column;align-items:flex-start;gap:7px;margin-top:4px}
#root .saree-promo-chips span{display:inline-flex;align-items:center;gap:7px;background:#E2F2AE;color:#4A7C00;font-weight:800;font-size:12px;padding:7px 12px;border-radius:999px;box-shadow:none}
#root .saree-promo-chips span svg{width:12px;height:12px;background:#6FCB00;color:#fff;border-radius:999px;padding:2px;box-sizing:content-box}
#root .saree-promo-art{flex:0 0 42%;width:42%;height:auto;max-width:160px;align-self:center;background:transparent;border-radius:0}
#root .saree-promo-art img{width:100%;height:auto;object-fit:contain;display:block}
#root .search{margin:6px 0 16px}
#root .service-grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:9px}
#root .service{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:8px;height:80px;padding:6px 2px;border:0;border-radius:22px;color:#fff;font-size:12.5px;font-weight:800;background:#A8E02A;box-shadow:none}
#root .service>span{display:grid;place-items:center;width:auto;height:auto;background:transparent;color:inherit;border-radius:0;box-shadow:none}
#root .service[data-service=restaurant]{background:#A8E02A;color:#141B0D}
#root .service[data-service=grocery]{background:#FF9A3D}
#root .service[data-service=vegetables]{background:#19B6A6}
#root .service[data-service=errand]{background:#FF6FA5}
#root .service.active{outline:2px solid #141B0D;outline-offset:2px}
#root .store-card{display:flex;flex-direction:row;align-items:center;gap:12px;padding:12px;border-radius:28px;background:#fff;border:1px solid #EDF0E6;box-shadow:0 2px 10px #0000000a;text-align:right}
#root .store-card .store-icon{flex:0 0 64px;width:64px;height:64px;border-radius:18px;overflow:hidden}
#root .store-card .store-icon img{width:100%;height:100%;object-fit:cover}
#root .store-card .store-main{flex:1;min-width:0}
#root .store-card .store-main>small{display:none}
#root .store-card .store-open{display:none}
#root .store-card:after{content:"\2190";flex:0 0 36px;width:36px;height:36px;border-radius:50%;background:#111;color:#fff;display:grid;place-items:center;font-size:16px}
.mobile-bottom-nav .nav-cart-wrap{position:relative;display:inline-grid;place-items:center}
.mobile-bottom-nav .saree-nav-count{position:absolute;top:-6px;left:-9px;min-width:16px;height:16px;padding:0 4px;border-radius:9px;background:#6FCB00;color:#fff;font-size:10px;font-style:normal;font-weight:800;display:grid;place-items:center}
.saree-role-label{margin:2px 0 0;font-size:11px;color:#6B7A55}
"""
wr('src/style.css', c)

h = rd('index.html')
old = '<link href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;500;600;700;800;900&display=swap" rel="stylesheet" />'
assert h.count(old) == 1, 'index fonts link'
h = h.replace(old, '<link href="https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800;900&family=Noto+Kufi+Arabic:wght@600;800&display=swap" rel="stylesheet" media="print" onload="this.media=\'all\'" />')
wr('index.html', h)

import re, subprocess, shutil
a = rd('src/App.tsx')
def _lazy(m):
    t = m.group(0)
    if 'loading=' in t or 'saree-hero-art' in t or 'SAREE_LOGO_SRC' in t:
        return t
    return t[:-2] + ' loading="lazy" decoding="async"/>' if t.endswith('/>') else t
a = re.sub(r'<img [^>]*?/>', _lazy, a)
wr('src/App.tsx', a)
c = rd('src/style.css')
c += """
img{background:linear-gradient(90deg,#eef1e6 25%,#f7f9f1 50%,#eef1e6 75%);background-size:200% 100%;animation:sareeShimmer 1.2s linear infinite}
img[src^="/brand/"]{background:none;animation:none}
@keyframes sareeShimmer{from{background-position:200% 0}to{background-position:-200% 0}}
"""
wr('src/style.css', c)
_im = shutil.which('convert') or shutil.which('magick')
if _im:
    for f, w in (('sari3-icon.png', 512), ('sari3-lockup-green.png', 640), ('sari3-lockup-white.png', 640)):
        fp = Path('public/brand/' + f)
        if fp.exists():
            subprocess.run([_im, str(fp), '-resize', str(w) + 'x' + str(w) + '>', '-strip', '-define', 'png:compression-level=9', str(fp)], check=False)

t = Path('tests/source-smoke.test.cjs').read_text(encoding='utf-8')
if HAVE_ART: t = t.replace("assert.ok(source.includes('src=\"/brand/saree-hero-illustration.svg\"'));", "assert.ok(source.includes('src=\"/brand/saree-hero-art.png\"'));")
t = t.replace("  assert.ok(source.includes('اطلب تاني'));\n", "")
Path('tests/source-smoke.test.cjs').write_text(t, encoding='utf-8')
print('patch-ui-314 applied ok')