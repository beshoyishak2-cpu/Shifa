#!/usr/bin/env python3
# 510: شاشة «حسابي» الجديدة (معاينة acct-light-2x / acct-dark-2x المعتمدة من بشوي).
# بيستبدل بلوك البروفايل القديم في App.tsx بمكوّن SareeAccount، ويسيب كارت
# «الحساب والأمان» زي ما هو (الأمان/كلمة السر/الإشعارات/خدمات الحساب/الشكوى/عن سريع/الخصوصية)
# وكمان قسم «اشتغل مع سريع». سطر «الدعم والمساعدة» اتشال من الكارت ده لأنه بقى في قائمة «عام».
import pathlib

p = pathlib.Path('src/App.tsx')
s = p.read_text(encoding='utf-8')
orig = s

# 1) الاستيراد
old_import = "import { SareeCarnivalCard, SareeCarnivalScreen, type LoyaltyCoupon } from './SareeCarnival';"
if s.count(old_import) != 1:
    raise SystemExit(f'patch-510: import: expected 1 match, found {s.count(old_import)}')
s = s.replace(old_import, old_import + "\nimport SareeAccount from './SareeAccount';", 1)

# 2) استبدال سطر شاشة البروفايل
lines = s.split('\n')
marker = '{role===\'customer\'&&tab===\'profile\'&&<div className="saree-profile">'
idx = [i for i, line in enumerate(lines) if line.lstrip().startswith(marker)]
if len(idx) != 1:
    raise SystemExit(f'patch-510: profile screen: expected 1 match, found {len(idx)}')
i = idx[0]
line = lines[i]

card_start = line.index('<div className="saree-profile-card">{signedInPhone&&<SareeSecurityRow/>}')
card_end = line.index('<SareeWorkSection/>')
card2 = line[card_start:card_end]

support_row = (
    '<button className="saree-menu-row" onClick={()=>setTab(\'support\')}>'
    '<span className="saree-menu-ico"><MessageCircle size={18}/></span>'
    '<b>الدعم والمساعدة</b><ChevronLeft size={17} className="saree-menu-chev"/></button>'
)
if card2.count(support_row) != 1:
    raise SystemExit(f'patch-510: support row: expected 1 match, found {card2.count(support_row)}')
card2 = card2.replace(support_row, '', 1)

account = (
    '<SareeAccount '
    "signedIn={!!(signedInPhone||currentUserId)} userId={currentUserId} name={customer.name||''} city={cityName()} "
    'dark={dark} onToggleDark={()=>setDark(!dark)} '
    'onGame={()=>{if(!currentUserId){requireLogin(()=>setCarnivalOpen(true));return}setCarnivalOpen(true)}} '
    "onReferral={()=>setTab('referral')} onOrders={()=>setTab('orders')} onFavorites={()=>setModal('profile-fav')} "
    "onAddresses={()=>setModal('addresses')} onProfile={()=>setModal('profile-address')} "
    "onSupport={()=>setTab('support')} onLogin={()=>setModal('login')} "
    'favoritesCount={favProducts.length} ordersCount={orders.filter(o=>o.kind!==\'مشوار خاص\').length} '
    "addressName={address.name||''}/>"
)
lead = line[:len(line) - len(line.lstrip())]
lines[i] = lead + marker + account + card2 + '<SareeWorkSection/></div>}'
s = '\n'.join(lines)

if s == orig:
    raise SystemExit('patch-510: nothing changed')
p.write_text(s, encoding='utf-8')
print('510: شاشة «حسابي» الجديدة + كارت الحساب والأمان زي ما هو')
