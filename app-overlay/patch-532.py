#!/usr/bin/env python3
# 532: شاشة «إشعار لكل العملاء».
# - تاب جديد في لوحة الأدمن (TAB_AR + مربع في القائمة الرئيسية + بلوك العرض).
# - زرار في صفحة الإعلانات يفتح نفس الشاشة.
# - ضغطة على إشعار العجلة تفتح شاشة العجلة (link_to = 'carnival').
# إضافة بس: مفيش أي تغيير في سلوك شاشة موجودة ولا في النصوص ولا حذف.
import pathlib
import sys

OPS = pathlib.Path('src/SareeOperationsPanel.tsx')
ADS = pathlib.Path('src/SareeAds.tsx')
APP = pathlib.Path('src/App.tsx')

# ─────────────────────────── 1) لوحة الأدمن ───────────────────────────
s = OPS.read_text(encoding='utf-8')

if 'SareeBroadcast' not in s:
    anchor = "import { sareePrompt, sareeConfirm } from './sareeDialog';"
    if anchor not in s:
        sys.exit('patch-532: sareeDialog import anchor missing in SareeOperationsPanel')
    s = s.replace(anchor, anchor + "\nimport SareeBroadcast from './SareeBroadcast';", 1)

if "broadcast:'إشعار لكل العملاء'" not in s:
    anchor = "sections:'أقسام الرئيسية', partner:'انضمام كشريك' };"
    if anchor not in s:
        sys.exit('patch-532: TAB_AR anchor missing')
    s = s.replace(anchor, "sections:'أقسام الرئيسية', broadcast:'إشعار لكل العملاء', partner:'انضمام كشريك' };", 1)

if "tile('🔔', 'إشعار لكل العملاء', 'broadcast')" not in s:
    anchor = "{tmatch('أقسام الرئيسية')&&tile('🧩', 'أقسام الرئيسية', 'sections')}"
    if anchor not in s:
        sys.exit('patch-532: admin tiles anchor missing')
    s = s.replace(anchor, anchor + "{tmatch('إشعار لكل العملاء')&&tile('🔔', 'إشعار لكل العملاء', 'broadcast')}", 1)

if "tab === 'broadcast'" not in s:
    anchor = "{role === 'admin' && tab === 'settings' && <div style={styles.card}><b id=\"ops-security\" tabIndex={-1}>الأمان</b>"
    if anchor not in s:
        sys.exit('patch-532: settings block anchor missing')
    block = ("{role === 'admin' && tab === 'broadcast' && <SareeBroadcast db={db} dark={dk} "
             "notify={(m: string) => say(m)} notifyE={(m: string) => say(m)} />}\n        ")
    s = s.replace(anchor, block + anchor, 1)

OPS.write_text(s, encoding='utf-8')

# ─────────────────────────── 2) زرار في صفحة الإعلانات ───────────────────────────
a = ADS.read_text(encoding='utf-8')
if 'saree-ads-broadcast' not in a:
    anchor = "      <h1>الإعلانات</h1>\n"
    if anchor not in a:
        sys.exit('patch-532: ads header anchor missing')
    btn = (
        "      <div style={{ display: 'grid', gap: 6, margin: '2px 0 12px' }}>\n"
        "        <button\n"
        "          type=\"button\"\n"
        "          onClick={() => { try { window.dispatchEvent(new CustomEvent('saree3:open-ops', { detail: { tab: 'broadcast' } })); } catch { /* المتصفح مش داعم */ } }}\n"
        "          style={{ border: 0, borderRadius: 14, padding: '13px 14px', background: '#FF5A1F', color: '#fff', font: 'inherit', fontWeight: 900, fontSize: 14, cursor: 'pointer', boxShadow: '0 8px 18px rgba(255,90,31,.22)' }}\n"
        "        >🔔 إشعار لكل العملاء</button>\n"
        "        <small className=\"muted\">من هنا تبعت إشعار لكل العملاء: عنوان ونص وكرت، وتشوف كام عميل هيوصله قبل الإرسال.</small>\n"
        "      </div>\n"
    )
    a = a.replace(anchor, anchor + btn, 1)
    ADS.write_text(a, encoding='utf-8')

# ─────────────────────────── 3) ضغطة إشعار العجلة ───────────────────────────
p = APP.read_text(encoding='utf-8')
if "link_to" not in p:
    anchor = "useEffect(()=>{void onPushTap((id,data)=>{"
    if anchor not in p:
        sys.exit('patch-532: onPushTap anchor missing')
    add = "if(data&&String(data.link_to||'')==='carnival'){setCarnivalOpen(true);return;}"
    p = p.replace(anchor, anchor + add, 1)
    APP.write_text(p, encoding='utf-8')

print('patch-532: ok')

# (532) نهاية الباتش — مفيش أي تغيير تاني.
