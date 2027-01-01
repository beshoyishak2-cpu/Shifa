#!/usr/bin/env python3
"""538 — إصلاحات جولة الويب على 537.

(١) شاشة «تم إرسال طلبك»: رقم الطلب كان فاضي («—») لأن الطلب لسه ما وصلش لقائمة
    الطلبات في اللحظة اللي الشاشة بتفتح فيها. بقى الباتش بيقرا `order_no` من
    الطلب نفسه بعد ما `create_shifa_order` بيرجع، فالرقم بيظهر على طول.
(٢) شيت عنوان التوصيل: كان بيرفض الحفظ لو مفيش نقطة على الخريطة. بقى الحفظ
    بيمشي بالشارع + القرية، والدبوس اختياري (لو موجود بيبعت إحداثيات للكابتن).
(٣) لو العنوان ناقص، «تأكيد الطلب» بيفتح شيت العنوان ومعاه سبب واضح مكتوب جوه
    الشيت بدل ما يفتح من غير أي رسالة.
(٤) تاب «أدائي» عند المندوب: كان بيفتح كـoverlay ثابت بملء الشاشة فبيغطي شريط
    التابات. بقى تاب عادي جوه الصفحة زي باقي التابات، وشريط التابات بيفضل شغال.
(٧) مفاتيح الدفع: الأدمن بقى بيقرا ويكتب نفس مفاتيح `saree_app_config` اللي
    الشيك أوت بيقراها (customer_wallet_enabled / customer_instapay_enabled)،
    وبيتم عمل مزامنة لـ`saree_app_settings` (اللي السيرفر بيرفض عليها) بنفس
    القيمة، فالمفتاح الواحد بيتحكم في اللي العميل شايفه واللي السيرفر بيقبله.
    مفيش أي قيمة بتتغيّر لوحدها — القيم الحالية بتتقرا زي ما هي.
(٨) لوحة الأدمن: «متاجر شغالة ٠ من ٤» كانت بتعدّ صفر لأن `sOpen` كان بيتنادى
    بمعرّف المتجر (نص) بدل كارت المتجر.
"""

from pathlib import Path

SRC = Path('src')
APP = SRC / 'App.tsx'
LOC = SRC / 'LocationSystem.tsx'
PERF = SRC / 'SareeCaptainPerformance.tsx'
OPS = SRC / 'SareeOperationsPanel.tsx'
BATCH = SRC / 'SareeBatch.tsx'
NOTICE = SRC / 'SareeUpdateNotice.tsx'
ROWS = SRC / 'saree-rows-unified.css'
GATE = SRC / 'SareeUpdateGate.tsx'


def load(p):
    return p.read_text(encoding='utf-8')


def save(p, s):
    p.write_text(s, encoding='utf-8')


def rep(text, old, new, n=1, label=''):
    found = text.count(old)
    if found != n:
        raise SystemExit(f'patch-538 [{label}]: expected {n} match(es) of {old[:80]!r}, found {found}')
    return text.replace(old, new)


# ───────────────────────── (١) رقم الطلب في شاشة النجاح ─────────────────────────
text = load(APP)
text = rep(
    text,
    "setOrderDone({id:String(data||''),number:'',total:sareePayable(",
    "let s3OrderNo='';"
    "if(data){try{const{data:s3NoRow}=await supabase.from('orders').select('order_no').eq('id',String(data)).maybeSingle();"
    "if(s3NoRow&&(s3NoRow as any).order_no!=null)s3OrderNo=String((s3NoRow as any).order_no)}catch{/* الرقم هييجي من قائمة الطلبات لو القراءة فشلت */}}"
    "setOrderDone({id:String(data||''),number:s3OrderNo,total:sareePayable(",
    label='order-number',
)

# ───────────────────── (٣) سبب واضح لما الشيت يفتح لوحده ─────────────────────
text = rep(
    text,
    "if(deliveryFee===null){notify('حدد عنوانك الأول عشان نعرف سعر التوصيل');window.dispatchEvent(new Event('saree3:open-address'));return}",
    "if(deliveryFee===null){window.dispatchEvent(new CustomEvent('saree3:open-address',{detail:{reason:'مفيش عنوان توصيل محفوظ — اكتب اسم الشارع واختار قريتك الأول عشان نحسب سعر التوصيل'}}));return}",
    label='reason-1',
)
text = rep(
    text,
    "if(areaUnreachable(address.lat,address.lng)){notifyE('التوصيل مش متاح في المنطقة دي');window.dispatchEvent(new Event('saree3:open-address'));return}",
    "if(areaUnreachable(address.lat,address.lng)){window.dispatchEvent(new CustomEvent('saree3:open-address',{detail:{reason:'التوصيل مش متاح في المنطقة دي — حرّك الدبوس أو اختار قريتك من الليستة'}}));return}",
    label='reason-2',
)
text = rep(
    text,
    "if(areaDisabled(address.area)){notifyE('مفيش توصيل حاليًا في المنطقة دي — اختار منطقة تانية من شاشة العنوان');window.dispatchEvent(new Event('saree3:open-address'));return}",
    "if(areaDisabled(address.area)){window.dispatchEvent(new CustomEvent('saree3:open-address',{detail:{reason:'مفيش توصيل حاليًا في المنطقة دي — اختار قرية تانية من الليستة'}}));return}",
    label='reason-3',
)
text = rep(
    text,
    "if(backendReady&&!address.street.trim()&&!exactAddr.trim())window.dispatchEvent(new Event('saree3:open-address'));return;",
    "if(backendReady&&!address.street.trim()&&!exactAddr.trim())window.dispatchEvent(new CustomEvent('saree3:open-address',{detail:{reason:'العنوان ناقص — اكتب اسم الشارع أو رقمه الأول، من غير كده الكابتن مش هيلاقيك'}}));return;",
    label='reason-4',
)

# ───────────────────────── (٤) «أدائي» يبقى تاب مش overlay ─────────────────────────
text = rep(
    text,
    "const goTab=(id:string)=>{if(id==='performance'){setModal('performance');return;}setTab(id);",
    "const goTab=(id:string)=>{if(id==='performance'){setTab('performance');setSelectedStore(null);setModal('');return;}setTab(id);",
    label='gotab',
)
text = rep(
    text,
    "{role==='driver'&&tab==='performance'&&<SareeSection name=\"أدائي\"><SareeCaptainPerformance onClose={()=>setTab('overview')}/></SareeSection>}",
    "{role==='driver'&&tab==='performance'&&<SareeSection name=\"أدائي\"><SareeCaptainPerformance inline onClose={()=>setTab('overview')}/></SareeSection>}",
    label='perf-inline',
)
# شريط التابات المكرر اللي كان بيتبني لما «أدائي» يتفتح كـmodal — مش محتاجينه بعد ما بقى تاب.
import re
extra_dock = re.search(r"\n \{role==='driver'&&modal==='performance'&&createPortal\(\(<nav[^\n]*\),document\.body\)\}", text)
if not extra_dock:
    raise SystemExit('patch-538 [perf-dock]: the duplicate courier dock line was not found')
text = text[:extra_dock.start()] + text[extra_dock.end():]

# ───────────────────────── (٨) عدّاد المتاجر الشغالة ─────────────────────────
text = rep(
    text,
    "activeStores={S.filter((x:any)=>sOpen(String(x.id))).length}",
    "activeStores={S.filter((x:any)=>sOpen(x)).length}",
    label='active-stores',
)
save(APP, text)

# ───────────────────── (٢) شيت العنوان: الحفظ من غير نقطة خريطة ─────────────────────
text = load(LOC)
text = rep(
    text,
    "const [open,setOpen]=useState(false),[busy,setBusy]=useState(false),[saving,setSaving]=useState(false),[geocoding,setGeocoding]=useState(false),[error,setError]=useState('');",
    "const [open,setOpen]=useState(false),[busy,setBusy]=useState(false),[saving,setSaving]=useState(false),[geocoding,setGeocoding]=useState(false),[error,setError]=useState('');\n"
    "  // سبب فتح الشيت لوحده (العنوان ناقص وقت «تأكيد الطلب») — بيظهر في أول الشيت.\n"
    "  const [reason,setReason]=useState('');",
    label='reason-state',
)
text = rep(
    text,
    "useEffect(()=>{const show=()=>setOpen(true);window.addEventListener('saree3:open-address',show);return()=>window.removeEventListener('saree3:open-address',show)},[]);",
    "useEffect(()=>{const show=(e?:any)=>{setReason(String((e as any)?.detail?.reason||''));setError('');setOpen(true)};"
    "window.addEventListener('saree3:open-address',show as any);return()=>window.removeEventListener('saree3:open-address',show as any)},[]);",
    label='reason-show',
)
text = rep(
    text,
    "    if(current.lat===null||current.lng===null){setError('حدد موقع التسليم من GPS أو حرّك الدبوس على الخريطة');return}\n",
    "    // الخريطة اختيارية: الشارع + القرية كفاية، والدبوس لو اتحط بيبعت إحداثيات للكابتن.\n",
    label='save-no-pin',
)
text = rep(
    text,
    "<div className=\"s3-coords\">{current.lat!==null?<><bdi>خط العرض: <span dir=\"ltr\">{current.lat.toFixed(5)}</span></bdi><span className=\"s3-coords-sep\">·</span><bdi>خط الطول: <span dir=\"ltr\">{(current.lng??0).toFixed(5)}</span></bdi></>:'حدد موقعك من الخريطة'}</div>",
    "<div className=\"s3-coords\">{current.lat!==null?<><bdi>خط العرض: <span dir=\"ltr\">{current.lat.toFixed(5)}</span></bdi><span className=\"s3-coords-sep\">·</span><bdi>خط الطول: <span dir=\"ltr\">{(current.lng??0).toFixed(5)}</span></bdi></>:'الخريطة اختيارية — الشارع والقرية كفاية'}</div>",
    label='coords-hint',
)
text = rep(
    text,
    "<p>حدد مكانك بدقة، وسيصل العنوان والإحداثيات للكابتن مع الطلب</p>",
    "<p>حدد مكانك بدقة، وسيصل العنوان والإحداثيات للكابتن مع الطلب</p>"
    "{reason&&<div role=\"alert\" style={{background:'#FFF1E6',border:'1px solid #F3C3A0',color:'#8A3E0B',borderRadius:10,padding:'9px 11px',fontSize:12,fontWeight:800,lineHeight:1.7,margin:'0 0 10px'}}>{reason}</div>}",
    label='reason-banner',
)
text = rep(
    text,
    "    setCurrent(a);setHasAddress(true);localStorage.setItem('saree3:selected-address',JSON.stringify(a));\n    window.dispatchEvent(new CustomEvent('saree3:address-selected',{detail:a}));setOpen(false);setError('');",
    "    setCurrent(a);setHasAddress(true);localStorage.setItem('saree3:selected-address',JSON.stringify(a));\n    window.dispatchEvent(new CustomEvent('saree3:address-selected',{detail:a}));setOpen(false);setError('');setReason('');",
    label='reason-clear',
)
save(LOC, text)

# ───────────────────── (٤) مكوّن الأداء: ثابت بس لما يبقى modal ─────────────────────
text = load(PERF)
text = rep(
    text,
    "export default function SareeCaptainPerformance({ onClose }: { onClose: () => void }) {",
    "export default function SareeCaptainPerformance({ onClose, inline = false }: { onClose: () => void; inline?: boolean }) {",
    label='perf-props',
)
text = rep(
    text,
    "  return <div style={{ position: 'fixed', inset: 0, zIndex: 2147483200, background: P.page, display: 'flex', flexDirection: 'column', direction: 'rtl', fontFamily: 'inherit', color: P.ink, overflowY: 'auto' }}>",
    "  // جوه تاب «أدائي» بيفضل في مسار الصفحة عشان شريط التابات تحت يفضل شغال،\n"
    "  // ولما يتفتح كـmodal بيفضل ثابت بملء الشاشة زي الأول.\n"
    "  const shell: React.CSSProperties = inline\n"
    "    ? { position: 'relative', zIndex: 1, background: P.page, color: P.ink, display: 'flex', flexDirection: 'column', direction: 'rtl', fontFamily: 'inherit', borderRadius: 18, border: '1px solid ' + P.line, overflow: 'hidden' }\n"
    "    : { position: 'fixed', inset: 0, zIndex: 2147483200, background: P.page, display: 'flex', flexDirection: 'column', direction: 'rtl', fontFamily: 'inherit', color: P.ink, overflowY: 'auto' };\n"
    "  return <div style={shell}>",
    label='perf-shell',
)
save(PERF, text)

# ─────────────── (٧) مفاتيح الدفع: مصدر واحد + مزامنة حارس السيرفر ───────────────
text = load(OPS)
text = rep(
    text,
    "  useEffect(() => { if (!db || !open) return; void db.from('saree_app_config').select('value').eq('key', 'customer_wallet_enabled').maybeSingle().then(({ data }) => {",
    "  // مفاتيح الدفع: الشيك أوت بيقرا customer_* من saree_app_config، فالأدمن بيقرا نفس الحاجة.\n"
    "  useEffect(() => { if (!db || !open) return; void db.from('saree_app_config').select('key,value').in('key', ['customer_wallet_enabled', 'customer_instapay_enabled']).then(({ data }: any) => {\n"
    "    const rows = Array.isArray(data) ? data : [];\n"
    "    const pick = (k: string): boolean | null => { const r = rows.find((x: any) => String(x.key) === k); if (!r) return null; const v = String(r.value ?? '').toLowerCase().replace(/\"/g, ''); return v === 'true' || v === '1' || v === 'on' || v === 'yes'; };\n"
    "    const w = pick('customer_wallet_enabled'), i = pick('customer_instapay_enabled');\n"
    "    if (w !== null || i !== null) setAppSettings(v => ({ ...v, ...(w === null ? {} : { mobile_wallet_enabled: w }), ...(i === null ? {} : { instapay_enabled: i }) }));\n"
    "  }); }, [open]);\n"
    "  useEffect(() => { if (!db || !open) return; void db.from('saree_app_config').select('value').eq('key', 'customer_wallet_enabled').maybeSingle().then(({ data }) => {",
    label='ops-read',
)
text = rep(
    text,
    "    const { error } = await db.rpc('saree_admin_update_payment_settings', { p_wallet_enabled: !!appSettings.mobile_wallet_enabled, p_instapay_enabled: !!appSettings.instapay_enabled, p_transfer_phone: appSettings.transfer_phone });\n    if (error) throw error;\n    await confirmPaymentSaved();\n    say('تم حفظ إعدادات الدفع.');",
    "    const { error } = await db.rpc('saree_admin_update_payment_settings', { p_wallet_enabled: !!appSettings.mobile_wallet_enabled, p_instapay_enabled: !!appSettings.instapay_enabled, p_transfer_phone: appSettings.transfer_phone });\n"
    "    if (error) throw error;\n"
    "    await confirmPaymentSaved();\n"
    "    // نفس القيمة في المفاتيح اللي العميل بيشوفها، عشان المفتاح الواحد يتحكم في الاتنين.\n"
    "    for (const [k, val] of [['customer_wallet_enabled', !!appSettings.mobile_wallet_enabled], ['customer_instapay_enabled', !!appSettings.instapay_enabled]] as [string, boolean][]) {\n"
    "      const { error: cfgErr } = await db.rpc('saree_admin_set_config', { p_key: k, p_value: val });\n"
    "      if (cfgErr) throw new Error('الإعداد اتسجل على السيرفر بس مفتاح العميل ما اتحدّثش: ' + cfgErr.message);\n"
    "    }\n"
    "    say('تم حفظ إعدادات الدفع.');",
    label='ops-write',
)
save(OPS, text)

text = load(BATCH)
text = rep(
    text,
    "function SareePaySwitch({ row }: { row: PayRow }) {\n  const { on, msg, busy, flip } = useCfgSwitch(row.key, row.dflt, row.onMsg, row.offMsg);",
    "// مفتاح الدفع بيكتب في saree_app_config (اللي العميل بيشوفه)، وبيزامن\n"
    "// saree_app_settings اللي السيرفر بيرفض عليه — بنفس القيمة، عشان ما يبقوش مقطوعين.\n"
    "async function syncPayGuard() {\n"
    "  if (!supabase) return;\n"
    "  try {\n"
    "    const [w, i, ph] = await Promise.all([\n"
    "      readCfg('customer_wallet_enabled'),\n"
    "      readCfg('customer_instapay_enabled'),\n"
    "      supabase.from('saree_private_settings').select('transfer_phone').eq('id', true).maybeSingle()\n"
    "    ]);\n"
    "    const phone = String((ph as any)?.data?.transfer_phone || '').trim();\n"
    "    // من غير رقم تحويل بنسيب صف الإعدادات زي ما هو بدل ما نمسح الرقم.\n"
    "    if (!phone) return;\n"
    "    await supabase.rpc('saree_admin_update_payment_settings', { p_wallet_enabled: !!w.value, p_instapay_enabled: !!i.value, p_transfer_phone: phone });\n"
    "  } catch { /* لو المزامنة فشلت، إعدادات الدفع في لوحة العمليات بتعملها بالرقم */ }\n"
    "}\n"
    "\n"
    "function SareePaySwitch({ row }: { row: PayRow }) {\n"
    "  const { on, msg, busy, flip } = useCfgSwitch(row.key, row.dflt, row.onMsg, row.offMsg, row.key === 'customer_cash_enabled' ? undefined : () => void syncPayGuard());",
    label='batch-guard',
)
save(BATCH, text)

# ───────── (معتمد من بشوي قبل كده) هيدر الدروار 150 → 172 + لينكات GitHub تبقى APKPure ─────────
text = load(ROWS)
text = rep(
    text,
    "#root .saree-menu-page .saree-menu-head{flex:none !important;height:150px !important;min-height:150px !important;",
    "#root .saree-menu-page .saree-menu-head{flex:none !important;height:172px !important;min-height:172px !important;",
    label='drawer-172',
)
save(ROWS, text)

APKPURE = 'https://apkpure.com/p/com.sari3.app'
APK_GITHUB = 'https://github.com/beshoyishak2-cpu/Shifa/releases/latest/download/app-release.apk'
if not GATE.exists():
    raise SystemExit('patch-538 [gate-apkpure]: SareeUpdateGate.tsx is missing (patch-537 should create it)')
text = load(GATE)
text = rep(text, "const DOWNLOAD_URL = '%s';" % APK_GITHUB, "const DOWNLOAD_URL = '%s';" % APKPURE, label='gate-apkpure')
save(GATE, text)

text = load(NOTICE)
text = rep(text, "const RELEASES = '%s';" % APK_GITHUB, "const RELEASES = '%s';" % APKPURE, label='notice-apkpure')
save(NOTICE, text)

print('patch-538: applied (1,2,3,4,7,8 + drawer 172 + APKPure links)')
