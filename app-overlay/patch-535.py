#!/usr/bin/env python3
"""535 — fixes from the build-534 web round.

1. زر تسجيل خروج في شاشات الحساب لكل دور (كان موجود في القائمة ☰ بس).
2. زرار «سجّل دخولك» للزائر في «طلباتي».
3. saree_scan_stale_orders: النداء بيبعت الوسيطين عشان PostgREST ميرجعش 300.
4. saree_public_courier_card: مبيتناداش من غير جلسة (كان بيرجع 401).
5. عدّاد «كل الطلبات» في الإدارة بيفصل المشاوير عن الطلبات.
6. زرار رفع صورة الكرت بالعربي بدل «Choose File / No file chosen».
7. القائمة الجانبية على شاشة الكمبيوتر بتختفي (كانت فاضلة مفتوحة وبتزنق المحتوى).
8. لو حفظ العنوان فشل، رسالة عربية واضحة بدل فشل صامت + محاولة تأمين صف profile.
"""

from pathlib import Path

ROOT = Path('.')
APP = ROOT / 'src' / 'App.tsx'
SETTINGS = ROOT / 'src' / 'SareeSettings.tsx'
BROADCAST = ROOT / 'src' / 'SareeBroadcast.tsx'
STYLE = ROOT / 'src' / 'style.css'


def rep(path: Path, old: str, new: str, count: int = 1) -> None:
    text = path.read_text(encoding='utf-8')
    found = text.count(old)
    if found != count:
        raise SystemExit(f'patch-535: expected {count} match(es) of {old[:70]!r} in {path}, found {found}')
    path.write_text(text.replace(old, new), encoding='utf-8')


# 1) تسجيل الخروج في شاشات الحساب
rep(
    APP,
    '<div className="saree-profile-card">{signedInPhone&&<SareeSecurityRow/>}',
    '<div className="saree-profile-card">{signedInPhone&&<SareeSecurityRow/>}{signedInPhone&&<SareeLogoutRow/>}',
)
rep(
    APP,
    '<h3>الأمان</h3><div className="saree-profile-card"><SareeSecurityRow/></div></section>',
    '<h3>الأمان</h3><div className="saree-profile-card"><SareeSecurityRow/></div>{signedInPhone&&<SareeLogoutRow/>}</section>',
)
rep(
    APP,
    "{actBusy?'جاري التنفيذ...':'حفظ أنواع الأكل'}</button></div>",
    "{actBusy?'جاري التنفيذ...':'حفظ أنواع الأكل'}</button></div>{signedInPhone&&<SareeLogoutRow/>}",
)
rep(
    SETTINGS,
    "import SareeSecurityRow from './SareeSecurityRow';",
    "import SareeSecurityRow, { SareeLogoutRow } from './SareeSecurityRow';",
)
rep(
    SETTINGS,
    '<div className="saree-profile-card" style={{ marginBottom: 12 }}><SareeSecurityRow/></div>',
    '<div className="saree-profile-card" style={{ marginBottom: 12 }}><SareeSecurityRow/></div>\n'
    '    <SareeLogoutRow/>',
)

# 2) زرار الدخول للزائر في «طلباتي»
rep(
    APP,
    '<Empty title="لا توجد طلبات" hint="سجّل دخولك عشان تشوف طلباتك."/>',
    '<div style={{ display: \'grid\', gap: 10, justifyItems: \'center\' }}>'
    '<Empty title="لا توجد طلبات" hint="سجّل دخولك عشان تشوف طلباتك."/>'
    '<button type="button" className="primary" onClick={() => setModal(\'login\')}>سجّل دخولك</button>'
    '</div>',
)

# 3) saree_scan_stale_orders — الوسيطين مع بعض (نسختين من الدالة، فالنداء المجرّد بيرجع 300)
rep(
    APP,
    "sb.rpc('saree_scan_stale_orders',{p_minutes:10})",
    "sb.rpc('saree_scan_stale_orders',{p_minutes:10,p_progress_minutes:15})",
)

# 4) saree_public_courier_card — من غير جلسة صحيحة بيرجع 401، فمننداهاش للزائر
rep(
    APP,
    "useEffect(()=>{if(!backendReady||!supabase||role!=='customer')return;const ids=",
    "useEffect(()=>{if(!backendReady||!supabase||role!=='customer'||!signedInPhone)return;const ids=",
)
rep(
    APP,
    "[backendReady,role,orders.map(o=>String(o.courierId||'')).join(',')]",
    "[backendReady,role,signedInPhone,orders.map(o=>String(o.courierId||'')).join(',')]",
)

# 5) عدّاد الطلبات في الإدارة يفصل المشاوير
rep(
    APP,
    '<span className="muted">{rows.length} طلب</span>',
    '<span className="muted">{(()=>{const s3o=rows.filter(o=>o.kind!==\'مشوار خاص\').length;const s3e=rows.length-s3o;'
    'return (filter as string)===\'admin\'?(s3o+\' طلب\'+(s3e?\' · \'+s3e+\' مشوار\':\'\')):(rows.length+\' طلب\')})()}</span>',
)

# 8) الطلب: تأمين صف profile + رسالة عربية واضحة لو حفظ العنوان فشل
rep(
    APP,
    "const {error:profileError}=await supabase.from('profiles').update({full_name:customer.name,phone:signedInPhone}).eq('id',user.id);if(profileError)throw profileError;",
    "const {error:profileError}=await supabase.from('profiles').update({full_name:customer.name,phone:signedInPhone}).eq('id',user.id);if(profileError)throw profileError;"
    "try{await supabase.rpc('saree_ensure_my_profile')}catch{/* الدالة لسه مش متسطّبة — نكمّل عادي */}",
)
rep(
    APP,
    'if(addrErr)throw addrErr;',
    "if(addrErr){const s3Code=String((addrErr as any)?.code||'');"
    "notifyE(s3Code==='23503'?'مش قادرين نحفظ عنوانك دلوقتي — حسابك محتاج تفعيل بسيط من الدعم. كلّمنا من «حسابي ← الدعم والشكاوى» وهنظبطها في دقيقة.':'تعذر حفظ عنوانك — جرّب تاني، ولو المشكلة فضلت كلّم الدعم من «حسابي».');"
    'throw addrErr;}',
)

# 6) زرار رفع صورة الكرت بالعربي
rep(
    BROADCAST,
    '{!isNativeApp() && <input id="s3b-file" type="file" accept="image/*" className="s3b-file" onChange={() => void upload()} />}',
    '{!isNativeApp() && <label htmlFor="s3b-file" className="s3b-file-btn">ارفع صورة من الجهاز</label>}'
    '{!isNativeApp() && <input id="s3b-file" type="file" accept="image/*" className="s3b-file" onChange={() => void upload()} />}',
)

# 7) القائمة الجانبية على الديسكتوب + ستايل زرار الرفع
css = STYLE.read_text(encoding='utf-8')
css += """
/* 535: القائمة الجانبية على شاشة الكمبيوتر كانت فاضلة مفتوحة وبتزنق المحتوى */
.app .layout{grid-template-columns:minmax(0,1fr)!important}
.app .layout>aside{display:none!important}
/* 535: زرار رفع صورة الكرت بالعربي بدل «Choose File / No file chosen» */
.s3b-file{position:absolute!important;width:1px!important;height:1px!important;opacity:0!important;overflow:hidden!important;clip:rect(0 0 0 0)!important}
.s3b-file-btn{display:inline-flex;align-items:center;justify-content:center;min-height:42px;padding:0 18px;border-radius:12px;border:1px solid var(--line,#dce5e0);background:var(--surface,#fff);color:var(--ink,#03233F);font:inherit;font-size:12px;font-weight:800;cursor:pointer}
"""
STYLE.write_text(css, encoding='utf-8')

print('patch-535: ok — 8 fixes applied')
