#!/usr/bin/env python3
"""527: drawer top block — guest sees only the login button, the account-type line is gone,
and the dark-mode switch moves into the menu list as a normal row. Signed in keeps name + phone."""
import pathlib, shutil

app = pathlib.Path('src/App.tsx')
t = app.read_text(encoding='utf-8')

OLD = ('<section className="drawer-tools"><div className="drawer-account"><b>{(signedInPhone||currentUserId)?<>مرحبًا <bdi dir="ltr">{signedInPhone||customer.name||\'بحسابك\'}</bdi></>:\'حسابك على سريع\'}</b>'
       '{backendReady&&!signedInPhone&&<button className="login-btn" onClick={()=>setModal(\'login\')}>دخول برقم الهاتف</button>}</div>'
       '<p className="drawer-role">نوع الحساب: {role===\'customer\'?\'عميل\':role===\'merchant\'?\'تاجر / صيدلية\':role===\'driver\'?\'مندوب\':\'إدارة\'} · يحدده اعتماد الإدارة</p>'
       '<button className="menu-link" onClick={()=>setDark(!dark)}>{dark?<Sun size={18}/>:<Moon size={18}/>} {dark?\'الوضع الفاتح\':\'الوضع الليلي\'}</button></section>')

NEW = ('<section className="drawer-tools">{(signedInPhone||currentUserId)'
       '?<div className="drawer-account"><b>{customer.name||\'بحسابك\'}</b>{!!(signedInPhone||customer.phone)&&<span className="drawer-phone" dir="ltr">{signedInPhone||customer.phone}</span>}</div>'
       ':(backendReady?<button className="login-btn drawer-login" onClick={()=>setModal(\'login\')}>تسجيل الدخول</button>:null)}</section>')

TOGGLE = ('<button className="menu-link" onClick={()=>setDark(!dark)}>{dark?<Sun size={18}/>:<Moon size={18}/>} {dark?\'الوضع الفاتح\':\'الوضع الليلي\'}</button>')

if 'drawer-login' in t:
    print('drawer block: already applied')
else:
    assert OLD in t, 'drawer block anchor not found'
    t = t.replace(OLD, NEW, 1)
    print('drawer block: replaced')

tail_old = '{signedInPhone&&<SareeLogoutRow/>}'
tail_new = TOGGLE + tail_old
if TOGGLE + tail_old in t:
    print('toggle row: already applied')
else:
    n = t.count(tail_old)
    assert n >= 1, 'logout row anchor not found'
    t = t.replace(tail_old, tail_new, 1)
    print('toggle row: moved into the list (anchor count %d)' % n)

app.write_text(t, encoding='utf-8')

CSS = """
/* ===== patch-527: القائمة الجانبية — الزائر يشوف زرار «تسجيل الدخول» بس، والوضع الليلي صف عادي في القائمة ===== */
.saree-drawer .drawer-tools{display:grid !important;gap:8px !important;align-items:center !important}
.saree-drawer .drawer-role{display:none !important}
.saree-drawer .drawer-account{display:grid !important;gap:2px !important;margin:0 !important}
.saree-drawer .drawer-account .drawer-phone{font-size:12.5px;font-weight:700;color:rgba(255,255,255,.92)}
.app.dark .saree-drawer .drawer-account .drawer-phone{color:#A9BCD6}
.saree-drawer .drawer-tools .drawer-login{width:100% !important;text-align:center !important;justify-content:center !important;border-radius:12px !important;padding:11px 14px !important;font-size:14px !important;font-weight:800 !important;background:#fff !important;color:#FF5A1F !important;border:0 !important}
.app.dark .saree-drawer .drawer-tools .drawer-login{background:#FF5A1F !important;color:#fff !important}
.saree-drawer .menu-link .s3-drawer-toggle-note{display:none}
"""

css = pathlib.Path('app-overlay/saree-rows-unified.css')
c = css.read_text(encoding='utf-8')
if 'patch-527' in c:
    print('css: already applied')
else:
    css.write_text(c.rstrip() + '\n' + CSS, encoding='utf-8')
    print('css: appended')
shutil.copyfile('app-overlay/saree-rows-unified.css', 'src/saree-rows-unified.css')
print('css copied to src')

# full-width guest login button (inline wins over the legacy .login-btn rules)
t2 = app.read_text(encoding='utf-8')
OLD_BTN = "<button className=\"login-btn drawer-login\" onClick={()=>setModal('login')}>"
NEW_BTN = "<button className=\"login-btn drawer-login\" style={{width:'100%',display:'block'}} onClick={()=>setModal('login')}>"
if NEW_BTN in t2:
    print('login button width: already applied')
elif OLD_BTN in t2:
    app.write_text(t2.replace(OLD_BTN, NEW_BTN, 1), encoding='utf-8')
    print('login button width: applied')
else:
    print('login button width: anchor not found')
