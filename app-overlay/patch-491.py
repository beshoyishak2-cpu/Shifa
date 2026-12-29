#!/usr/bin/env python3
"""patch-491: هيدر الرئيسية زي المرجع + صف التصنيفات (كل تصنيف لوحده) + أيقونات التصنيفات كملفات.

الهيدر:
- اللوجو (سريع + الأسكوتر) في يمين الهيدر ملاصق للحافة، والأسكوتر على أقصى اليمين زي المرجع.
- الجرس بيظهر لكل الزوار جنب زر القائمة بنفس الحجم، وبادج الإشعارات عليه لما يبقى فيه إشعارات.
- زرار «تسجيل الدخول» اتشال من الهيدر — الدخول للزائر من القائمة الجانبية.
- شريط البحث جوه البلوك البرتقالي بمقاس المرجع (34dp، حواف 16dp).

التصنيفات:
- مفيش كارت حواليهم: كل تصنيف لوحده على خلفية الصفحة (أبيض فاتح / #16202E ليلي)،
  حواف مدوّرة 20، من غير حدود، وظل خفيف جدًا. صف أفقي بيسكرول، 4 ظاهرين من التمانية.
- الأيقونات بقت ملفات /icons/cat/cat-<key>-light.svg و -dark.svg (اتنين في الـDOM،
  والتبديل فاتح/ليلي بـCSS، فمفيش فلاش)، من غير صندوق أبيض ورا الأيقونة.
- المضغوط/الملموس برتقالي.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APP = ROOT / 'src' / 'App.tsx'
CSS = ROOT / 'src' / 'style.css'

CAT_KEYS = "['restaurant','home_kitchen','grocery','vegetables','errand','cafe','pharmacy','doctors']"

app = APP.read_text(encoding='utf-8')

# 1) اللوجو مكان زر العنوان في هيدر الرئيسية
old_brand = "{(role==='customer'&&tab==='home'&&!selectedStore&&!restOpen)?<SareeHomeLocButton/>:<div className=\"brand\">"
assert app.count(old_brand) == 1, 'home brand anchor'
new_brand = ("{(role==='customer'&&tab==='home'&&!selectedStore&&!restOpen)?<div className=\"brand s3h-brand\">"
             "<img className=\"s3h-logo-word\" src=\"/brand/sari3-word-w.png\" alt=\"سريع\"/>"
             "<img className=\"s3h-logo-art\" src=\"/brand/sari3-mark-w.svg\" alt=\"\"/></div>"
             ":<div className=\"brand\">")
app = app.replace(old_brand, new_brand, 1)

# 2) الجرس لكل الزوار + شيل زرار تسجيل الدخول من الهيدر
old_actions = "{backendReady&&!signedInPhone&&!currentUserId&&<button className=\"head-login\" onClick={()=>setModal('login')}>تسجيل الدخول</button>}{!!signedInPhone&&<button className=\"icon-btn saree-bell\""
assert app.count(old_actions) == 1, 'head actions anchor'
app = app.replace(old_actions, "{<button className=\"icon-btn saree-bell\"", 1)

# 3) صف التصنيفات: غلاف خفيف (مفيش كارت) حوالين الصف
old_open = "<div className=\"section-title\"><h2>التصنيفات</h2></div><div className=\"service-grid\">"
assert app.count(old_open) == 1, 'categories open anchor'
app = app.replace(old_open, "<div className=\"section-title\"><h2>التصنيفات</h2></div><div className=\"s3-cats-row\"><div className=\"service-grid\">", 1)

old_close = "{x.closed?<i className=\"soon-badge\">قريباً</i>:null}</button>)}</div>"
assert app.count(old_close) == 1, 'categories close anchor'
app = app.replace(old_close, old_close + "</div>", 1)

# 4) أيقونات التصنيفات كملفات (فاتح/ليلي) بدل الإنلاين SVG
old_icon = "<span>{x.icon==='scooter'?"
assert app.count(old_icon) == 1, 'category icon anchor'
new_icon = ("<span>{" + CAT_KEYS + ".includes(x.id)"
            "?<><img className=\"cat-ic cat-ic-l\" src={'/icons/cat/cat-'+x.id+'-light.svg'} alt=\"\" aria-hidden=\"true\"/>"
            "<img className=\"cat-ic cat-ic-d\" src={'/icons/cat/cat-'+x.id+'-dark.svg'} alt=\"\" aria-hidden=\"true\"/></>"
            ":x.icon==='scooter'?")
app = app.replace(old_icon, new_icon, 1)

APP.write_text(app, encoding='utf-8')

css = CSS.read_text(encoding='utf-8')
css_add = "/* patch-491: هيدر الرئيسية زي المرجع + صف التصنيفات (كل تصنيف لوحده) */\n#root header.s3h-hero{flex-wrap:nowrap!important;align-items:center!important;gap:6px!important;padding:calc(6px + var(--s3-safe-top,env(safe-area-inset-top,0px))) 14px 0!important;min-height:0!important;border-radius:0!important;justify-content:space-between!important}\n#root header.s3h-hero .s3h-brand{display:flex!important;flex-direction:row-reverse!important;align-items:center;gap:7px;margin:0!important;flex:none}\n#root header.s3h-hero .s3h-logo-word{width:62px;height:24px;object-fit:contain;display:block}\n#root header.s3h-hero .s3h-logo-art{width:50px;height:34px;object-fit:contain;display:block}\n#root header.s3h-hero .head-actions{gap:2px!important;margin-right:auto}\n#root header.s3h-hero .icon-btn{width:44px;height:44px;min-width:44px;min-height:44px;display:grid;place-items:center;background:transparent!important;border:0;color:#fff!important}\n#root header.s3h-hero .saree-bell{background:transparent!important;border-radius:0!important}\n#root .s3h-searchbar{padding:8px 16px 8px!important;border-radius:0 0 20px 20px!important;gap:0!important}\n#root .s3h-searchbar .s3h-search{height:34px!important;border-radius:17px!important;padding:0 14px!important}\n#root .s3h-searchbar .s3h-ph{font-size:12.5px!important}\n/* صف التصنيفات: كل تصنيف لوحده على خلفية الصفحة، من غير كارت ولا حدود */\n#root .s3-cats-row{background:transparent!important;border:0!important;border-radius:0!important;box-shadow:none!important;padding:0!important;margin:2px 0 18px!important}\n#root .s3-cats-row .service-grid{display:flex!important;grid-template-columns:none!important;gap:8px!important;margin:0!important;padding:2px 0 10px!important;overflow-x:auto;overflow-y:hidden;scrollbar-width:none;-webkit-overflow-scrolling:touch;scroll-snap-type:none!important;justify-content:flex-start!important}\n#root .s3-cats-row .service-grid::-webkit-scrollbar{display:none}\n#root .s3-cats-row .service{flex:0 0 auto!important;width:78px!important;min-width:0!important;max-width:none!important;min-height:78px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:5px;padding:8px 4px;border:0!important;border-radius:20px;background:#fff!important;box-shadow:0 3px 10px rgba(15,23,42,.07);color:#0F172A;font-size:12px;font-weight:700;line-height:1.2;white-space:nowrap;scroll-snap-align:none!important}\n#root .s3-cats-row .service>span{width:auto!important;height:auto!important;aspect-ratio:auto!important;background:transparent!important;border-radius:0!important;box-shadow:none!important;display:grid!important;place-items:center!important}\n#root .s3-cats-row .service .cat-ic{display:block!important;width:40px!important;height:40px!important;object-fit:contain!important;background:none!important;border-radius:0!important;box-shadow:none!important;animation:none!important;padding:0!important}\n#root .s3-cats-row .service .cat-ic-d{display:none!important}\n#root .app.dark .s3-cats-row .service .cat-ic-l{display:none!important}\n#root .app.dark .s3-cats-row .service .cat-ic-d{display:block!important}\n#root .s3-cats-row .service.active,#root .s3-cats-row .service:active{outline:none!important;background:#FFF1E8!important;color:#FF5A1F!important;border:1.5px solid #FF5A1F!important;box-shadow:0 4px 12px rgba(255,90,31,.18)!important}\n#root .app.dark .s3-cats-row .service{background:#16202E!important;color:#EAF2FA}\n#root .app.dark .s3-cats-row .service.active,#root .app.dark .s3-cats-row .service:active{background:#3A2118!important;color:#FF8A50!important;border-color:#FF5A1F!important;box-shadow:0 4px 12px rgba(255,90,31,.22)!important}\n"
if 'patch-491' not in css:
    CSS.write_text(css.rstrip() + '\n' + css_add, encoding='utf-8')

print('patch-491 applied (home header + categories row + category icon files)')
