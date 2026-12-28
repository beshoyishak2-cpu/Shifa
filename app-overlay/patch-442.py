# -*- coding: utf-8 -*-
"""442: الحاجات المعتمدة المستنية مع الشريط الجديد.

1) شاشة الدخول: الهيدر الكحلي يمتد لعرض الشاشة كامل (مفيش فراغ على الجنب، ولا خط رمادي).
2) قاعدة العنوان: لو فيه عنوان محفوظ (محلي أو الافتراضي على الحساب) مفيش إذن موقع ومفيش شريط تنبيه.
3) شيب «الجديد» عند المندوب: نص #0F172A على البرتقالي (القاعدة القديمة كانت على كلاس مش موجود).
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AUTO = ROOT / 'src' / 'SareeAutoLocation.tsx'
CSS = ROOT / 'src' / 'style.css'

CSS_BLOCK = """
/* ===== 442: هيدر شاشة الدخول بعرض الشاشة + شيب «الجديد» ===== */
.overlay.s3auth-overlay{padding-left:0!important;padding-right:0!important}
@media(max-width:700px){.overlay.s3auth-overlay{padding-left:0!important;padding-right:0!important}}
.overlay.s3auth-overlay .s3auth{border-radius:0!important;box-shadow:none!important}
.s3auth-head{margin-left:-22px!important;margin-right:-22px!important;width:calc(100% + 44px)!important;border-radius:0 0 26px 26px!important}
@media(max-width:700px){.s3auth-head{margin-left:-22px!important;margin-right:-22px!important;width:calc(100% + 44px)!important}}
.s3auth-head .s3auth-logo{transform:scale(1.15);transform-origin:bottom center}
body:has(.saree-splash) .mobile-bottom-nav:not(.saree-role-nav){display:none!important}
body:has(.s3-loc-overlay) .mobile-bottom-nav:not(.saree-role-nav){display:none!important}
body:has(.s3-intro) .mobile-bottom-nav:not(.saree-role-nav){display:none!important}
.app.dark .s3auth-head,.dark .s3auth-head,html.s3-night .s3auth-head{background:var(--s3-dark)!important}
#root .s3-role-driver .s3-mo-tab.on{background:#FF5A1F!important;border-color:#FF5A1F!important;color:#0F172A!important}
#root .s3-role-driver .s3-mo-tab.on b{background:#0F172A!important;color:#fff!important}
.app.dark #root .s3-role-driver .s3-mo-tab.on b{background:#0F172A!important;color:#fff!important}
"""

HELPERS = """const ADDR_KEY='saree3:selected-address';
// 442: العنوان المحفوظ على الجهاز — أساس قرار «مفيش داعي نسأل على الموقع».
const localAddressExists=()=>{
  const a=readJSON(ADDR_KEY);
  if(!a)return false;
  const area=String(a.area||'').trim();
  const street=String(a.street||'').trim();
  const lat=Number(a.lat),lng=Number(a.lng);
  if(!area||area==='غير محدد')return false;
  return Boolean(street||(isFinite(lat)&&isFinite(lng)&&lat!==0&&lng!==0));
};"""

EFFECT = """  // 442: لو العميل عنده عنوان محفوظ (محلي أو الافتراضي على حسابه) مش بنسأل على إذن الموقع
  // ومش بنطلع شريط التنبيه. القراءة مرة واحدة عند الفتح، وكاش محلي عشان القرار فوري وبدون نت.
  useEffect(()=>{
    let alive=true;
    if(localAddressExists())setHasAddress(true);
    else if(authSession()){
      void (async()=>{
        try{
          const rows:any=await rest('customer_addresses?select=id,is_default,area,street&archived_at=is.null&order=is_default.desc,created_at.desc&limit=1');
          if(alive&&Array.isArray(rows)&&rows.length)setHasAddress(true);
        }catch{/* من غير نت أو من غير تسجيل دخول: القرار على المحلي بس */ }
      })();
    }
    const onSaved=()=>{
      if(!alive)return;
      if(localAddressExists()){setHasAddress(true);setPhase(p=>p==='snack'?'off':p)}
    };
    window.addEventListener('saree3:address-selected',onSaved);
    window.addEventListener('saree3:addresses-changed',onSaved);
    return ()=>{alive=false;window.removeEventListener('saree3:address-selected',onSaved);window.removeEventListener('saree3:addresses-changed',onSaved)};
  },[]);

"""

src = AUTO.read_text(encoding='utf-8')

if 'localAddressExists' not in src:
    assert "const ADDR_KEY='saree3:selected-address';" in src
    src = src.replace("const ADDR_KEY='saree3:selected-address';", HELPERS, 1)

    anchor = "  const [snackWhy,setSnackWhy]=useState<'denied'|'no-fix'|'unsupported'|'services-off'|'no-address'>('no-address');"
    assert anchor in src
    src = src.replace(anchor, anchor + "\n  const [hasAddress,setHasAddress]=useState<boolean>(()=>localAddressExists());", 1)

    a2 = "  const finishIntro=()=>{markIntroSeen();"
    assert a2 in src
    src = src.replace(a2, EFFECT + a2, 1)

    a3 = "  const start=async()=>{\n    if(starting)return;"
    assert a3 in src
    src = src.replace(a3, "  const start=async()=>{\n    if(starting)return;\n    if(hasAddress){finishIntro();setPhase('off');return}", 1)

    a4 = "  const fallback=(reason:GeoFail|'no-address')=>{"
    assert a4 in src
    src = src.replace(a4, a4 + "\n    if(hasAddress)return;", 1)

    a5 = "  const locateInBackground=async(opts:{silent?:boolean}={})=>{"
    assert a5 in src
    src = src.replace(a5, a5 + "\n    if(hasAddress)return;", 1)

    AUTO.write_text(src, encoding='utf-8')
    print('442: قاعدة العنوان اتضافت')
else:
    print('442: قاعدة العنوان موجودة قبل كده')

css = CSS.read_text(encoding='utf-8')
marker = '/* ===== 442:'
if marker in css:
    css = css[:css.index(marker)]
css = css.rstrip() + '\n' + CSS_BLOCK
CSS.write_text(css, encoding='utf-8')
print('442: هيدر الدخول + شيب الجديد اتضافوا')
