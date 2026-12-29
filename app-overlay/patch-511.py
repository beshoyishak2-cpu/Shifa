#!/usr/bin/env python3
# 511: شاشة «ملفي الشخصي» + فولباك الاسم وتاريخ الانضمام.
# 1) تاب جديد my-profile (مسجّل في تابات العميل عشان التنقل ميرجعش للرئيسية).
# 2) سطر «الملف الشخصي» في شاشة الحساب يفتح الشاشة الجديدة بدل شيت «بياناتي وعناويني».
# 3) الشاشة نفسها: ٣ كروت + الإعدادات + حذف الحساب + الإصدار (كلها بدون أي تغيير في الداتابيز).
import pathlib

p = pathlib.Path('src/App.tsx')
s = p.read_text(encoding='utf-8')
orig = s

def once(old, new, label):
    global s
    n = s.count(old)
    if n != 1:
        raise SystemExit(f'patch-511: {label}: expected 1 match, found {n}')
    s = s.replace(old, new, 1)

# 1) الاستيراد
once(
    "import SareeAccount from './SareeAccount';",
    "import SareeAccount from './SareeAccount';\nimport SareeProfileScreen from './SareeProfileScreen';",
    'import'
)

# 2) التاب الجديد في تابات العميل
once(
    "customer:['home','search','cart','orders','errand','prescription','my-rx','doctors','support','referral','profile','wallet','complaint']",
    "customer:['home','search','cart','orders','errand','prescription','my-rx','doctors','support','referral','profile','my-profile','wallet','complaint']",
    'tabs'
)

# 3) سطر «الملف الشخصي» في شاشة الحساب يفتح الشاشة الجديدة
once(
    "onProfile={()=>setModal('profile-address')} onSupport={()=>setTab('support')}",
    "onProfile={()=>setTab('my-profile')} onSupport={()=>setTab('support')}",
    'account row'
)

# 4) بلوك الشاشة الجديدة قبل بلوك البروفايل
anchor = " {role==='customer'&&tab==='profile'&&<div className=\"saree-profile\">"
once(
    anchor,
    " {role==='customer'&&tab==='my-profile'&&<SareeProfileScreen signedIn={!!(signedInPhone||currentUserId)} userId={currentUserId} name={customer.name||''} city={cityName()} dark={dark} build={String(SAREE_BUILD_TAG)} onToggleDark={()=>setDark(!dark)} onEdit={()=>setModal('profile-address')} notify={notify}/>}\n"
    + anchor,
    'screen block'
)

# 5) تفضيل الإشعارات + لوحة طلبات حذف الحساب
once(
    "import SareeProfileScreen from './SareeProfileScreen';",
    "import SareeProfileScreen from './SareeProfileScreen';\n"
    "import SareeDeleteRequests from './SareeDeleteRequests';\n"
    "import { notifPrefOn, setNotifPref } from './sareeNotifPref';",
    'imports 2'
)

# قراءة التفضيل مع البروفايل عند الفتح
once(
    "from('profiles').select('role,full_name,phone')",
    "from('profiles').select('role,full_name,phone,notifications_enabled')",
    'profile select'
)
once(
    "SAREE_REAL_ROLE=String(profile.data?.role||'');",
    "SAREE_REAL_ROLE=String(profile.data?.role||'');try{setNotifPref((profile.data as any)?.notifications_enabled!==false)}catch{}",
    'pref sync'
)

# الإشعارات بتتفلتر بالتفضيل: لو مقفول مفيش سحب إشعارات
once(
    "const pull=async()=>{const qn=()=>",
    "const pull=async()=>{if(!notifPrefOn()){setNotifs([]);return;}const qn=()=>",
    'notif filter'
)

# لوحة الإدارة: طلبات حذف الحساب
once(
    " {role==='admin'&&tab==='users'&&(()=>{",
    " {role==='admin'&&tab==='users'&&<SareeDeleteRequests userId={currentUserId} notify={notify}/>}\n"
    " {role==='admin'&&tab==='users'&&(()=>{",
    'admin panel'
)

if s == orig:
    raise SystemExit('patch-511: nothing changed')
p.write_text(s, encoding='utf-8')
print('511: شاشة «ملفي الشخصي» + فولباك الاسم والتاريخ')
