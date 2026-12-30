#!/usr/bin/env python3
# 513: شاشة «حسابي» بتبدأ بالهيدر الملوّن على طول تحت شريط الحالة —
# شيلنا الشريط الأبيض اللي فيه اللوجو، وأيقونات ☰ والجرس بقت جوه الهيدر البرتقالي.
# وكمان: شاشة الكرنفال بقت بترندر مرة واحدة على مستوى التطبيق بدل ما تكون جوه
# بلوك الرئيسية — عشان زرار «لف العجلة» يشتغل من تاب «حسابي».
# ملاحظة: الهيدر بعد patch-481 بقى فيه className، فبنلاقيه بالـregex مش بنص ثابت.
import pathlib
import re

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
m = re.search(r"<header[^>]*>\{tab!=='prescription'", s)
if not m:
    raise SystemExit('patch-513: header open: not found')
s = s[:m.start()] + "{!(role==='customer'&&tab==='profile')&&" + s[m.start():]
j = s.index('</header>', m.start() + 20) + len('</header>')
s = s[:j] + '}' + s[j:]

# 3) شاشة الكرنفال: من بلوك الرئيسية → مرة واحدة على مستوى التطبيق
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
print('513: الهيدر الملوّن بقى أول الشاشة + شاشة العجلة بقت على مستوى التطبيق')
