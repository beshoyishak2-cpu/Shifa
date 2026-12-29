#!/usr/bin/env python3
"""patch-481: هيدر الرئيسية للعميل — بلوك ملوّن فيه «التوصيل لـ» + العنوان وخانة البحث.

الشكل زي كسول بألوان سريع:
1) اللوجو (الكلمة + السكوتر) بيتشال من هيدر الرئيسية.
2) الهيدر كله بيبقى بلوك ملوّن (كحلي أو برتقالي — SAREE_HOME_HERO) بحواف سفلية دائرية:
   - فوق على اليمين: «التوصيل لـ» سطر صغير + العنوان (أو «حدد مكانك») + سهم صغير،
     وبيفتح شيت العنوان. الهامبرجر والجرس فضلوا على الشمال في مكانهم.
   - تحت جوه نفس البلوك: خانة بحث بيضا بحواف دائرية كبيرة، أيقونة البحث جوه على الشمال.
3) شريط العنوان القديم اللي كان تحت الهيدر بيتشال من الرئيسية (بقى في الهيدر).
4) مفيش أي تغيير تاني في الصفحة.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APP = ROOT / 'src' / 'App.tsx'
CSS = ROOT / 'src' / 'style.css'

app = APP.read_text(encoding='utf-8')
css = CSS.read_text(encoding='utf-8')

# 1) أيقونة المايك
old = "Percent, Trash2, Minus } from 'lucide-react';"
new = "Percent, Trash2, Minus, Mic } from 'lucide-react';"
assert app.count(old) == 1, 'lucide import anchor'
app = app.replace(old, new, 1)

# 2) لون بلوك الهيدر (كحلي أو برتقالي)
old = 'function SareeWorkSection(){'
assert app.count(old) == 1, 'SareeWorkSection anchor'
block = '''/* patch-481: لون بلوك هيدر الرئيسية — 'navy' أو 'orange' */
const SAREE_HOME_HERO: 'navy' | 'orange' = 'navy';

/* patch-481: «التوصيل لـ» + العنوان + سهم — بياخد مكان اللوجو في هيدر الرئيسية */
function SareeHomeLocButton(){
 const readLabel=()=>{try{const j=JSON.parse(localStorage.getItem('saree3:selected-address')||'null');const a=String(j?.area||'').trim();const s=String(j?.street||'').trim();if(a&&a!=='غير محدد')return a;return s||'حدد مكانك'}catch{/* */}return 'حدد مكانك'};
 const [label,setLabel]=useState<string>(readLabel);
 useEffect(()=>{const upd=()=>setLabel(readLabel());window.addEventListener('saree3:address-selected',upd);window.addEventListener('saree3:addresses-changed',upd);return()=>{window.removeEventListener('saree3:address-selected',upd);window.removeEventListener('saree3:addresses-changed',upd)}},[]);
 return <button type="button" className="s3h-loc" aria-label="تغيير عنوان التوصيل" onClick={()=>{try{window.dispatchEvent(new Event('saree3:open-address'))}catch{/* */}}}>
  <span className="s3h-loc-txt"><small>التوصيل لـ</small><b>{label}</b></span>
  <span className="s3h-loc-chev" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round"><path d="m6 9 6 6 6-6"/></svg></span>
 </button>;
}
'''
# 2b) حالة «البحث ثابت فوق» — لما سطر العنوان يطلع بره الشاشة
old = 'export default function App(){'
assert app.count(old) == 1, 'App component anchor'
pin = ('export default function App(){\n'
       '/* patch-481: البحث بيثبت فوق لما سطر العنوان يطلع بره الشاشة (زي كسول) */\n'
       'const [s3hPin,setS3hPin]=useState(false);\n'
       'useEffect(()=>{const onScroll=()=>{const h=document.querySelector(".s3h-hero");setS3hPin(!!h&&h.getBoundingClientRect().bottom<=0)};window.addEventListener("scroll",onScroll,{passive:true});onScroll();return()=>{window.removeEventListener("scroll",onScroll)}},[]);')
app = app.replace(old, pin, 1)

app = app.replace(old, block + old, 1)

# 3) كلاس البلوك على الهيدر
old = '<header>{tab!==\'prescription\''
assert app.count(old) == 1, 'header open anchor'
new = "<header className={(role==='customer'&&tab==='home'&&!selectedStore&&!restOpen)?('s3h-hero s3h-hero-'+SAREE_HOME_HERO):''}>{tab!=='prescription'"
app = app.replace(old, new, 1)

# 4) المكان بدل اللوجو
old = '<div className="brand"><span className="brand-lock" role="img" aria-label="سريع"><i className="bl-word"></i><i className="bl-art"></i></span></div>'
new = "{(role==='customer'&&tab==='home'&&!selectedStore&&!restOpen)?<SareeHomeLocButton/>:<div className=\"brand\"><span className=\"brand-lock\" role=\"img\" aria-label=\"سريع\"><i className=\"bl-word\"></i><i className=\"bl-art\"></i></span></div>}"
assert app.count(old) == 1, 'brand anchor'
app = app.replace(old, new, 1)

# 5) صف البحث يدخل جوه الهيدر (تحت صف المكان) — وخانة البحث لوحدها زي كسول
old_row = '</header><SareeUpdateNotice'
assert app.count(old_row) == 1, 'header close anchor'
row_after = ('</header>'
             '{(role===\'customer\'&&tab===\'home\'&&!selectedStore&&!restOpen)&&<div className={"s3h-searchbar-slot"+(s3hPin?" s3h-slot-on":"")}><div className={"s3h-searchbar s3h-hero-"+SAREE_HOME_HERO+(s3hPin?" s3h-pinned":"")}>'
             '<button type="button" className="s3h-search" aria-label="بحث" onClick={()=>{setSelectedStore(null);setTab(\'search\')}}>'
             '<span className="s3h-ph">دور على مطعم، صيدلية، خضار...</span>'
             '<Search size={18} className="s3h-search-ico" aria-hidden="true"/></button></div></div>}'
             '<SareeUpdateNotice')
app = app.replace(old_row, row_after, 1)

# 6) شريط العنوان القديم يختفي من الرئيسية (بقى في الهيدر)
old = "showBar={role==='customer'&&tab==='home'&&!selectedStore&&!restOpen}"
assert app.count(old) == 1, 'location bar anchor'
app = app.replace(old, 'showBar={false}', 1)

# 6.5) الشريط السفلي: «البحث» يتشال و«المفضلة» تاخد مكانه (نفس الترتيب والشكل)
old = """<button className={tab==='search'?'active':''} aria-current={tab==='search'?'page':undefined} onClick={()=>{setTab('search');setSelectedStore(null)}}><span className="s3-tab-ico"><Search size={20}/></span><span>البحث</span></button>"""
assert app.count(old) == 1, 'bottom nav search anchor'
new = """<button className={modal==='profile-fav'?'active':''} aria-current={modal==='profile-fav'?'page':undefined} onClick={()=>{setSelectedStore(null);setModal('profile-fav')}}><span className="s3-tab-ico"><Heart size={20}/></span><span>المفضلة</span></button>"""
app = app.replace(old, new, 1)

APP.write_text(app, encoding='utf-8')

# 7) الستايل
css_add = '''
/* patch-481: بلوك هيدر الرئيسية (كسول) — «التوصيل لـ» + العنوان وخانة البحث */
#root header.s3h-hero{flex-wrap:wrap;align-items:center;gap:10px;padding:__HPT__px 16px __HPB__px!important;min-height:0!important;border-bottom:0;border-radius:0;background:#0F172A;color:#fff;position:relative;top:auto;z-index:5}
#root .s3h-searchbar-slot{position:relative;height:__SLOT__px}
#root .s3h-searchbar{background:#0F172A;padding:__SBT__px 16px __SBB__px;border-radius:0 0 24px 24px;display:flex;align-items:center}
#root .s3h-searchbar.s3h-pinned{position:fixed;top:env(safe-area-inset-top,0px);left:0;right:0;z-index:60;box-shadow:0 6px 18px rgba(15,23,42,.18)}
#root .s3h-searchbar.s3h-hero-orange{background:#FF5A1F!important}
#root header.s3h-hero.s3h-hero-orange{background:#FF5A1F!important}
#root header.s3h-hero .s3h-loc{display:flex;align-items:center;gap:6px;flex:none;background:transparent;border:0;padding:2px 0;margin:0;font:inherit;cursor:pointer;max-width:100%}
#root header.s3h-hero .s3h-loc-txt{display:flex;flex-direction:column;align-items:flex-start;line-height:1.2;min-width:0}
#root header.s3h-hero .s3h-loc-txt small{font-size:10.5px;font-weight:600;color:#fff;opacity:.85}
#root header.s3h-hero .s3h-loc-txt b{font-size:16px;font-weight:800;color:#fff;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:196px}
#root header.s3h-hero .s3h-loc-chev{display:grid;place-items:center;width:16px;height:16px;color:#fff;opacity:.9;flex:none}
#root header.s3h-hero .s3h-loc-chev svg{display:block;width:16px;height:16px}
#root header.s3h-hero.s3h-hero-orange .s3h-loc-txt small,#root header.s3h-hero.s3h-hero-orange .s3h-loc-txt b,#root header.s3h-hero.s3h-hero-orange .s3h-loc-chev{color:#0F172A}
#root header.s3h-hero .icon-btn{color:#fff}
#root header.s3h-hero.s3h-hero-orange .icon-btn{color:#0F172A}
#root header.s3h-hero .saree-bell{background:rgba(255,255,255,.18);border-radius:999px}
#root header.s3h-hero.s3h-hero-orange .saree-bell{background:rgba(255,255,255,.45)}
#root#root#root header.s3h-hero .head-login{background:rgba(255,255,255,.16)!important;border:1px solid rgba(255,255,255,.4)!important;color:#fff!important}
#root#root#root header.s3h-hero.s3h-hero-orange .head-login{background:rgba(255,255,255,.38)!important;border-color:rgba(15,23,42,.16)!important;color:#0F172A!important}
#root .s3h-searchbar .s3h-search{flex:1 1 auto;width:100%;min-width:0;height:48px;display:flex;align-items:center;gap:10px;padding:0 18px;border-radius:24px;background:#fff;border:1px solid rgba(15,23,42,.05);box-shadow:0 2px 8px rgba(15,23,42,.10);color:#94A3B8;font:inherit;cursor:pointer}
#root .s3h-searchbar .s3h-search-ico{flex:none;color:#64748B;order:-1}
#root .s3h-searchbar .s3h-ph{flex:1 1 auto;min-width:0;font-size:13px;font-weight:500;color:#94A3B8;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;text-align:right}
#root .app.dark header.s3h-hero,#root .app.dark .s3h-searchbar{background:#16202E}
#root .app.dark .s3h-searchbar.s3h-hero-orange{background:#FF5A1F!important}
#root .app.dark .s3h-searchbar .s3h-search{background:#0F172A;border-color:rgba(248,250,252,.08)}
#root .app.dark .s3h-searchbar.s3h-hero-orange .s3h-search{background:#fff}
'''
import os as _os
_TRIM = int(_os.environ.get('S3H_TRIM', '12') or 0)
if _TRIM == 12:
    _hpt, _hpb, _sbt, _sbb = 12, 8, 6, 10
elif _TRIM == 24:
    _hpt, _hpb, _sbt, _sbb = 8, 4, 4, 8
else:
    _hpt, _hpb, _sbt, _sbb = 12, 8, 6, 10
for _k, _v in (('__HPT__', _hpt), ('__HPB__', _hpb), ('__SBT__', _sbt), ('__SBB__', _sbb), ('__SLOT__', 48 + _sbt + _sbb)):
    css_add = css_add.replace(_k, str(_v))

if 'patch-481: بلوك هيدر الرئيسية' not in css:
    css = css.rstrip() + '\n' + css_add
CSS.write_text(css, encoding='utf-8')

print('patch-481 applied (hero=navy, trim=%d, block=%dpx)' % (_TRIM, _hpt + _hpb + 48 + _sbt + _sbb))
