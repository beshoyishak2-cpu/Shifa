#!/usr/bin/env python3
# 513: شاشة «حسابي» (و«ملفي الشخصي») بيبدأوا بالهيدر الملوّن على طول تحت شريط الحالة —
# شيلنا الشريط الأبيض اللي فيه اللوجو، وأيقونات ☰ والجرس بقت جوه الهيدر البرتقالي.
import pathlib

p = pathlib.Path('src/App.tsx')
s = p.read_text(encoding='utf-8')
orig = s

def once(old, new, label):
    global s
    n = s.count(old)
    if n != 1:
        raise SystemExit(f'patch-513: {label}: expected 1 match, found {n}')
    s = s.replace(old, new, 1)

# 1) أيقونات الهيدر بقت جوه شاشة الحساب
once(
    "onSupport={()=>setTab('support')} onLogin={()=>setModal('login')}",
    "onSupport={()=>setTab('support')} onLogin={()=>setModal('login')} onMenu={()=>setModal('menu')} onNotifs={openNotifs} unread={unreadCount}",
    'account icons'
)

# 2) مفيش شريط أبيض فوق شاشة الحساب (الملف الشخصي بيسيب الشريط عشان زرار الرجوع)
once(
    " <header>{tab!=='prescription'&&",
    " {!(role==='customer'&&tab==='profile')&&<header>{tab!=='prescription'&&",
    'header open'
)
once(
    "</button>}</div></header><SareeUpdateNotice",
    "</button>}</div></header>}<SareeUpdateNotice",
    'header close'
)

# 3) شاشة الكرنفال بقت بترندر مرة واحدة على مستوى التطبيق —
#    قبل كده كانت جوه بلوك الرئيسية، فزرار «لف العجلة» في «حسابي» كان بيفتح الحالة
#    من غير ما الشاشة تظهر (كانت بتظهر من الرئيسية بس).
once(
    "{carnivalOpen&&<SareeCarnivalScreen onClose={()=>setCarnivalOpen(false)} onOrder={()=>{setCarnivalOpen(false);setTab('home')}} notify={notify}/>}",
    "",
    'carnival screen out of home'
)
once(
    "{!splashDone&&<SareeSplash/>}",
    "{!splashDone&&<SareeSplash/>}\n {carnivalOpen&&<SareeCarnivalScreen onClose={()=>setCarnivalOpen(false)} onOrder={()=>{setCarnivalOpen(false);setTab('home')}} notify={notify}/>}",
    'carnival screen global'
)

if s == orig:
    raise SystemExit('patch-513: nothing changed')
p.write_text(s, encoding='utf-8')
print('513: الهيدر الملوّن بقى أول الشاشة في «حسابي» و«ملفي الشخصي»')
