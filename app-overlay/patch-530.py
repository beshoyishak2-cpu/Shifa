#!/usr/bin/env python3
"""530: القائمة بقت صفحة كاملة زي باقي الشاشات — هيدر 150px برتقالي فيه العنوان وزر الإغلاق
وزرار «تسجيل الدخول» الأبيض جواه، وتحته كارت واحد مستدير بكل صفوف القائمة (أيقونة + عنوان +
سهم) بنفس مقاسات صفوف صفحة «حسابي»، وتسجيل الخروج في كارت لوحده.
كمان نافذة تأكيد تسجيل الخروج: زرارين متساويين 48px بينهم 12px، «إلغاء» بإطار هادي و«تأكيد»
أحمر ثابت بنص أبيض — وده بيطبق على كل النوافذ اللي بتستخدم نفس المكوّن."""
import pathlib, shutil

app = pathlib.Path('src/App.tsx')
css = pathlib.Path('app-overlay/saree-rows-unified.css')
dlg = pathlib.Path('src/sareeDialog.ts')

NEW_MENU = (
    "{modal==='menu'&&<div className=\"overlay saree-menu-overlay\" onClick={()=>setModal('')}>"
    "<div className=\"dialog saree-drawer saree-menu-page\" onClick={e=>e.stopPropagation()}>"
    "<header className=\"saree-menu-head\">"
    "<div className=\"saree-menu-top\"><h2>القائمة</h2>"
    "<button className=\"saree-menu-x\" onClick={()=>setModal('')} aria-label=\"إغلاق\"><X size={17}/></button></div>"
    "{(signedInPhone||currentUserId)?<div className=\"saree-menu-account\"><b>{customer.name||'بحسابك'}</b>"
    "{!!(signedInPhone||customer.phone)&&<span className=\"saree-menu-phone\" dir=\"ltr\">{signedInPhone||customer.phone}</span>}</div>"
    ":(backendReady?<button className=\"saree-menu-login\" onClick={()=>setModal('login')}>تسجيل الدخول</button>:null)}"
    "</header>"
    "<div className=\"saree-menu-body\">"
    "<div className=\"saree-menu-card\">"
    "{navItems.map(([id,label,Icon])=><button className=\"saree-menu-row\" key={id} onClick={()=>goTab(id)}>"
    "<span className=\"saree-menu-ico\"><Icon size={17}/></span><span className=\"saree-menu-lab\">{label}</span>"
    "<ChevronLeft size={17} className=\"saree-menu-chev\"/></button>)}"
    "<button className=\"saree-menu-row\" onClick={()=>setDark(!dark)}>"
    "<span className=\"saree-menu-ico\">{dark?<Sun size={17}/>:<Moon size={17}/>}</span>"
    "<span className=\"saree-menu-lab\">{dark?'الوضع الفاتح':'الوضع الليلي'}</span>"
    "<ChevronLeft size={17} className=\"saree-menu-chev\"/></button>"
    "</div>"
    "{signedInPhone&&<div className=\"saree-menu-card saree-menu-logout\"><SareeLogoutRow/></div>}"
    "</div></div></div>}"
)

CSS = """
/* ===== patch-530: القائمة صفحة كاملة — هيدر 150px + الدخول جواه + كارت صفوف زي «حسابي» ===== */
.overlay.saree-menu-overlay{padding:0 !important;place-items:stretch !important}
.dialog.saree-drawer.saree-menu-page{width:100% !important;max-width:none !important;height:100% !important;max-height:100dvh !important;border-radius:0 !important;padding:0 !important;background:#F8FAFC !important;display:flex !important;flex-direction:column !important;overflow-y:auto !important;text-align:right !important}
.app.dark .dialog.saree-drawer.saree-menu-page{background:#0F172A !important}
#root .saree-menu-page .saree-menu-head{flex:none !important;height:150px !important;min-height:150px !important;align-items:stretch !important;padding-bottom:0 !important;margin:0 !important;background:#FF5A1F !important;border-radius:0 0 26px 26px !important;padding:0 16px !important;display:flex !important;flex-direction:column !important;justify-content:center !important;gap:12px !important;overflow:hidden !important}
.saree-menu-page .saree-menu-top{display:flex !important;align-items:center !important;justify-content:space-between !important;gap:10px !important}
#root .saree-menu-page .saree-menu-head h2{margin:0 !important;padding:0 !important;background:transparent !important;border:0 !important;box-shadow:none !important;font-size:19px !important;font-weight:900 !important;color:#fff !important;letter-spacing:-.2px !important;line-height:1.15 !important}
.saree-menu-page .saree-menu-x{width:38px !important;height:38px !important;min-width:38px !important;border-radius:13px !important;border:0 !important;background:rgba(255,255,255,.22) !important;color:#fff !important;display:grid !important;place-items:center !important;padding:0 !important;position:static !important;top:auto !important;left:auto !important}
.saree-menu-page .saree-menu-x svg{width:17px !important;height:17px !important}
.saree-menu-page .saree-menu-login{width:100% !important;height:46px !important;min-height:46px !important;border:0 !important;border-radius:14px !important;background:#fff !important;color:#FF5A1F !important;font-family:inherit !important;font-size:13px !important;font-weight:900 !important;box-shadow:0 2px 8px rgba(15,23,42,.10) !important;padding:0 !important;display:grid !important;place-items:center !important}
.saree-menu-page .saree-menu-account{display:flex !important;align-items:center !important;justify-content:space-between !important;gap:10px !important;height:46px !important;min-height:46px !important;padding:0 14px !important;border-radius:14px !important;background:rgba(255,255,255,.18) !important}
.saree-menu-page .saree-menu-account b{font-size:14px !important;font-weight:900 !important;color:#fff !important}
.saree-menu-page .saree-menu-phone{font-size:12px !important;font-weight:700 !important;color:rgba(255,255,255,.92) !important}
.saree-menu-page .saree-menu-body{flex:1 1 auto !important;padding:14px !important;display:flex !important;flex-direction:column !important;gap:12px !important}
.saree-menu-page .saree-menu-card{background:#fff !important;border:1px solid #E3E9EF !important;border-radius:16px !important;box-shadow:0 6px 18px rgba(15,23,42,.07) !important;overflow:hidden !important;display:flex !important;flex-direction:column !important}
.saree-menu-page .saree-menu-row{display:flex !important;align-items:center !important;gap:11px !important;width:100% !important;min-height:54px !important;padding:11px 13px !important;border:0 !important;border-top:1px solid #E3E9EF !important;border-radius:0 !important;background:transparent !important;color:#0F172A !important;font-family:inherit !important;text-align:right !important;box-shadow:none !important}
.saree-menu-page .saree-menu-row:first-child{border-top:0 !important}
.saree-menu-page .saree-menu-row:active{background:#F8FAFC !important}
.saree-menu-page .saree-menu-ico{width:32px !important;height:32px !important;flex:0 0 32px !important;border-radius:10px !important;background:#F1F5FA !important;color:#0F172A !important;display:grid !important;place-items:center !important}
.saree-menu-page .saree-menu-ico svg{width:17px !important;height:17px !important;stroke-width:1.9 !important}
.saree-menu-page .saree-menu-lab{font-size:12px !important;font-weight:800 !important;color:#0F172A !important;line-height:1.3 !important}
.saree-menu-page .saree-menu-chev{width:17px !important;height:17px !important;flex:0 0 17px !important;color:#5B6B7C !important;margin-inline-start:auto !important}
.saree-menu-page .saree-menu-logout .saree-logout-row{width:100% !important;margin:0 !important;min-height:54px !important;padding:11px 13px !important;border:0 !important;border-radius:0 !important;justify-content:flex-start !important;gap:11px !important;background:transparent !important;color:#B4231F !important;box-shadow:none !important}
.saree-menu-page .saree-menu-logout .saree-logout-row b{font-size:12px !important;font-weight:800 !important;color:#B4231F !important}
.saree-menu-page .saree-menu-logout .saree-logout-row svg{width:17px !important;height:17px !important}
.app.dark .saree-menu-page .saree-menu-head{background:#16202E !important}
.app.dark .saree-menu-page .saree-menu-card{background:#131B2E !important;border-color:rgba(169,188,214,.16) !important;box-shadow:0 6px 18px rgba(0,0,0,.35) !important}
.app.dark .saree-menu-page .saree-menu-row{border-top-color:rgba(169,188,214,.16) !important;color:#F8FAFC !important}
.app.dark .saree-menu-page .saree-menu-row:active{background:rgba(255,255,255,.04) !important}
.app.dark .saree-menu-page .saree-menu-ico{background:rgba(255,255,255,.06) !important;color:#F8FAFC !important}
.app.dark .saree-menu-page .saree-menu-lab{color:#F8FAFC !important}
.app.dark .saree-menu-page .saree-menu-chev{color:#A9BCD6 !important}
.app.dark .saree-menu-page .saree-menu-logout .saree-logout-row{background:transparent !important;color:#FF8A5B !important}
.app.dark .saree-menu-page .saree-menu-logout .saree-logout-row b{color:#FF8A5B !important}
"""

# ---------- 1) drawer markup ----------
src = app.read_text(encoding='utf-8')
if 'saree-menu-page' in src:
    print('menu markup: already applied')
else:
    start = src.find("{modal==='menu'&&")
    if start < 0:
        raise SystemExit('menu anchor not found')
    end = src.find('</div></div>}', start)
    if end < 0:
        raise SystemExit('menu end marker not found')
    end += len('</div></div>}')
    old = src[start:end]
    src = src[:start] + NEW_MENU + src[end:]
    app.write_text(src, encoding='utf-8')
    print('menu markup: replaced %d chars' % len(old))

# ---------- 2) drawer css (style.css is the file the app actually loads) ----------
style = pathlib.Path('src/style.css')
MARK = '/* ===== patch-530'
for target in (css, style):
    t = target.read_text(encoding='utf-8')
    i = t.find(MARK)
    if i >= 0:
        t = t[:i].rstrip() + '\n'
    target.write_text(t + CSS, encoding='utf-8')
    print('%s: written' % target.name)

# ---------- 3) confirm dialog buttons (option 1) ----------
d = dlg.read_text(encoding='utf-8')
OLD_ROW = "const row = document.createElement('div'); row.style.cssText = 'display:flex;gap:10px;width:100%';"
NEW_ROW = "const row = document.createElement('div'); row.style.cssText = 'display:flex;gap:12px;width:100%';"
OLD_MK = ("b.style.cssText = 'flex:1;border:0;border-radius:14px;min-height:48px;padding:12px 16px;font:inherit;font-weight:800;font-size:15px;' "
          "+ (primary ? (danger ? 'background:#B4231F;color:#0F172A' : 'background:#FF5A1F;color:#fff') : "
          "(dk ? 'background:#0B101B;color:#A9BCD6;border:1px solid rgba(169,188,214,.35)' : 'background:#FFE1D1;color:#0F172A'));")
NEW_MK = ("b.style.cssText = 'flex:1 1 0;min-width:0;border-radius:14px;min-height:48px;height:48px;padding:0 14px;font:inherit;font-weight:800;font-size:15px;display:grid;place-items:center;' "
          "+ (primary ? (danger ? 'background:#B4231F;color:#fff;border:0' : 'background:#FF5A1F;color:#fff;border:0') : "
          "(dk ? 'background:transparent;color:#A9BCD6;border:1px solid rgba(169,188,214,.45)' : 'background:transparent;color:#0F172A;border:1px solid #E3E9EF'));")
if NEW_MK in d:
    print('dialog buttons: already applied')
elif OLD_MK in d:
    d = d.replace(OLD_MK, NEW_MK, 1)
    d = d.replace(OLD_ROW, NEW_ROW, 1)
    dlg.write_text(d, encoding='utf-8')
    print('dialog buttons: applied')
else:
    raise SystemExit('dialog button anchor not found')

shutil.copyfile('app-overlay/saree-rows-unified.css', 'src/saree-rows-unified.css')
print('css copied to src')
