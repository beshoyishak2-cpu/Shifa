#!/usr/bin/env python3
"""528: القائمة — المساحة البرتقالية العلوية ترجع لارتفاعها المريح بعد ما اتشال منها العنوان
وسطور نوع الحساب. الزرار بيفضل عرض كامل في النص، وقفل القائمة (X) جوه البلوك بمسافة مظبوطة."""
import pathlib, shutil

app = pathlib.Path('src/App.tsx')
css = pathlib.Path('app-overlay/saree-rows-unified.css')
c = css.read_text(encoding='utf-8')

CSS = """
/* ===== patch-528: ارتفاع مريح للبلوك العلوي في القائمة بعد شيل العنوان وسطر نوع الحساب ===== */
.saree-drawer h2{padding:22px 20px 0 !important}
.saree-drawer .drawer-tools{display:flex !important;flex-direction:column !important;justify-content:center !important;align-items:stretch !important;gap:10px !important;min-height:72px !important;padding:14px 20px 22px !important}
.saree-drawer .drawer-tools .drawer-account{justify-items:flex-start !important;text-align:right !important}
.saree-drawer .drawer-tools .drawer-login{margin:0 !important;min-height:46px !important;line-height:1.4 !important}
.saree-drawer .close{top:14px !important;left:14px !important;width:34px !important;height:34px !important;display:grid !important;place-items:center !important;margin:0 !important}
.app.dark .saree-drawer h2{padding:22px 20px 0 !important}
"""

if 'patch-528' in c:
    print('css: already applied')
else:
    css.write_text(c.rstrip() + '\n' + CSS, encoding='utf-8')
    print('css: appended')

# زر الدخول: عرض كامل + أبيض بنص برتقالي في الحالتين (إنلاين عشان يغلب أي ستايل قديم)
t2 = app.read_text(encoding='utf-8')
OLD_BTN = "<button className=\"login-btn drawer-login\" style={{width:'100%',display:'block'}} onClick={()=>setModal('login')}>"
NEW_BTN = "<button className=\"login-btn drawer-login\" style={{width:'100%',display:'block',background:'#fff',color:'#FF5A1F',fontWeight:800,border:0}} onClick={()=>setModal('login')}>"
if NEW_BTN in t2:
    print('login button colours: already applied')
elif OLD_BTN in t2:
    app.write_text(t2.replace(OLD_BTN, NEW_BTN, 1), encoding='utf-8')
    print('login button colours: applied')
else:
    print('login button colours: anchor not found')

shutil.copyfile('app-overlay/saree-rows-unified.css', 'src/saree-rows-unified.css')
print('css copied to src')
