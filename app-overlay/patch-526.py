#!/usr/bin/env python3
"""526: admin/ops panel visual system — separated dark cards, status chips,
one primary button per card, wide search, section titles with counts, shorter ids.
Pure styling: no element removed, no logic changed."""
import pathlib

p = pathlib.Path('src/SareeOperationsPanel.tsx')
t = p.read_text(encoding='utf-8')
done, miss = [], []

def rep(old, new, label, required=True):
    global t
    if new and new in t and old not in t:
        done.append(label + ' (already)')
        return
    if old not in t:
        miss.append(label)
        return
    t = t.replace(old, new, 1)
    done.append(label)

# ---- 1. palette: dark cards get a real surface + border
rep(
"  const P = dk\n"
"    ? { page: '#0F172A', card: '#0F172A', line: '#0F172A', chip: '#0F172A', chipTx: '#FF5A1F', text: '#F8FAFC', sub: '#A9BCD6', inputBg: '#0F172A', inputTx: '#F8FAFC', reply: '#0F172A', amt: '#FF5A1F', ok: '#FF5A1F', scheme: 'dark' as const }\n"
"    : { page: '#F7F8F5', card: '#fff', line: '#F8FAFC', chip: '#ffe1d1', chipTx: '#0F172A', text: '#0F172A', sub: '#5b6b7c', inputBg: '#F7F8F5', inputTx: '#0F172A', reply: '#ffe1d1', amt: '#0F172A', ok: '#0F172A', scheme: 'light' as const };",
"  const P = dk\n"
"    ? { page: '#0F172A', card: '#16202E', line: '#243244', chip: '#22303F', chipTx: '#FF5A1F', text: '#F8FAFC', sub: '#A9BCD6', inputBg: '#1B2637', inputTx: '#F8FAFC', reply: '#1E2C3D', amt: '#FF5A1F', ok: '#3DD68C', bad: '#FF6B5E', scheme: 'dark' as const }\n"
"    : { page: '#F7F8F5', card: '#fff', line: '#EDF1F5', chip: '#FFE1D1', chipTx: '#0F172A', text: '#0F172A', sub: '#5b6b7c', inputBg: '#F7F8F5', inputTx: '#0F172A', reply: '#FFE1D1', amt: '#0F172A', ok: '#1E7B4D', bad: '#B4231F', scheme: 'light' as const };",
'palette')

# ---- 2. cards: keep 16 radius/14 padding, softer shadow in light, none in dark
rep(
"    card: { contentVisibility: 'auto', containIntrinsicSize: 'auto 160px', minWidth: 0, maxWidth: '100%', overflowWrap: 'anywhere', boxSizing: 'border-box', border: '1px solid ' + P.line, borderRadius: 16, padding: 14, display: 'grid', gridTemplateColumns: 'minmax(0, 1fr)', gap: 9, background: P.card, boxShadow: '0 3px 12px #123c2d08' },",
"    card: { contentVisibility: 'auto', containIntrinsicSize: 'auto 160px', minWidth: 0, maxWidth: '100%', overflowWrap: 'anywhere', boxSizing: 'border-box', border: '1px solid ' + P.line, borderRadius: 16, padding: 14, display: 'grid', gridTemplateColumns: 'minmax(0, 1fr)', gap: 9, background: P.card, boxShadow: dk ? 'none' : '0 3px 12px #123c2d08' },",
'card style')

# ---- 3. raw buttons become the quiet/secondary weight; btn() keeps its orange primary
rep(
"    button: { border: 0, borderRadius: 12, padding: '9px 11px', background: '#FF5A1F', color: '#0F172A', fontWeight: 700 },",
"    button: { border: 0, borderRadius: 12, padding: '9px 11px', background: P.chip, color: P.chipTx, fontWeight: 800, fontSize: 13 },",
'base button style')

# ---- 4. status chip + section title helpers
rep(
"  const btn = (label: string, action: () => void, secondary = false) =>",
"  const stChip = (label: string, kind?: 'ok' | 'bad' | 'busy') => { const on = kind === 'ok'; const bd = kind === 'ok' ? P.ok : kind === 'bad' ? P.bad : 'transparent'; const fg = kind === 'ok' ? P.ok : kind === 'bad' ? P.bad : P.chipTx; return <span style={{ borderRadius: 999, padding: '4px 10px', fontSize: 11, fontWeight: 800, whiteSpace: 'nowrap', background: on || kind === 'bad' ? 'transparent' : P.chip, color: fg, border: '1px solid ' + bd }}>{label}</span>; };\n"
"  const secTitle = (label: string, count?: number) => <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 8 }}><b style={{ fontSize: 13.5 }}>{label}</b>{typeof count === 'number' ? <span style={{ ...styles.muted, fontWeight: 800 }}>{count}</span> : null}</div>;\n"
"  const btn = (label: string, action: () => void, secondary = false) =>",
'helpers')

# ---- 5. wide search field
rep(
"  const searchBox = (k: string, ph: string) => <div style={{ display: 'flex', alignItems: 'center', gap: 8, background: P.inputBg, border: '1px solid ' + P.line, borderRadius: 12, padding: '4px 12px' }}><span style={{ color: P.sub, fontSize: 14 }}>🔍</span><input value={listQuery[k] || ''} onChange={e => setListQuery(v => ({ ...v, [k]: e.target.value }))} placeholder={ph} style={{ flex: 1, minWidth: 0, border: 0, outline: 0, background: 'transparent', color: P.inputTx, font: 'inherit', fontSize: 13, padding: '8px 0' }} />",
"  const searchBox = (k: string, ph: string) => <div style={{ display: 'flex', alignItems: 'center', gap: 8, background: P.inputBg, border: '1px solid ' + P.line, borderRadius: 14, padding: '4px 14px', minHeight: 46 }}><span style={{ color: P.sub, fontSize: 15 }}>🔍</span><input value={listQuery[k] || ''} onChange={e => setListQuery(v => ({ ...v, [k]: e.target.value }))} placeholder={ph} style={{ flex: 1, minWidth: 0, border: 0, outline: 0, background: 'transparent', color: P.inputTx, font: 'inherit', fontSize: 13.5, padding: '11px 0' }} />",
'search box')

# ---- 6. section titles with the count on the other side
for old, new, label in [
    ("<b>إدارة الطلبات ({adminOrders.filter(orderMatches).length})</b>",
     "{secTitle('إدارة الطلبات', adminOrders.filter(orderMatches).length)}", 'title orders'),
    ("<b>إدارة العملاء ({adminCustomers.length})</b>",
     "{secTitle('إدارة العملاء', adminCustomers.length)}", 'title customers'),
    ("<b>إدارة التجار والمتاجر ({adminMerchants.length})</b>",
     "{secTitle('إدارة التجار والمتاجر', adminMerchants.length)}", 'title merchants'),
    ("<b>إدارة المنتجات ({adminProducts.length})</b>",
     "{secTitle('إدارة المنتجات', adminProducts.length)}", 'title products'),
    ("<b>صندوق شكاوى العملاء (الإجمالي {supportTickets.length} · محتاجة رد {supportTickets.filter(needsReply).length})</b>",
     "{secTitle('صندوق شكاوى العملاء', supportTickets.length)}", 'title support'),
    ("<b>طلبات التوريد ({settlements.length})</b>",
     "{secTitle('طلبات التوريد', settlements.length)}", 'title settlements'),
    ("<b>إيصالات الدفع المعلقة ({receipts.length})</b>",
     "{secTitle('إيصالات الدفع المعلقة', receipts.length)}", 'title receipts'),
    ("<b>طلبات الانضمام الجديدة ({applications.length})</b>",
     "{secTitle('طلبات الانضمام الجديدة', applications.length)}", 'title applications'),
    ("<b>أقسام الرئيسية</b>",
     "{secTitle('أقسام الرئيسية', sections.length)}", 'title sections'),
    ("<b>المدفوعات والمحافظ</b>",
     "{secTitle('المدفوعات والمحافظ')}", 'title finance'),
    ("<b>تقارير وإحصائيات التشغيل</b>",
     "{secTitle('تقارير وإحصائيات التشغيل')}", 'title reports'),
]:
    rep(old, new, label)

# ---- 7. order status as a chip
rep(
"<b>{money(o.total)} · {({pending:'جديد',accepted:'مقبول',preparing:'قيد التجهيز',ready_for_pickup:'جاهز للاستلام',picked_up:'تم الاستلام',delivered:'تم التسليم',cancelled:'ملغي'} as any)[o.status] || o.status}</b>",
"<div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 8, flexWrap: 'wrap' }}><b style={{ fontSize: 14 }}>{money(o.total)}</b>{stChip(({pending:'جديد',accepted:'مقبول',preparing:'قيد التجهيز',ready_for_pickup:'جاهز للاستلام',picked_up:'تم الاستلام',delivered:'تم التسليم',cancelled:'ملغي'} as any)[o.status] || String(o.status), o.status === 'delivered' ? 'ok' : o.status === 'cancelled' ? 'bad' : undefined)}</div>",
'order status chip')

# ---- 8. filter row as chips
rep(
"background: P.chip, color: P.chipTx, borderRadius: 12, padding: '8px 12px', fontSize: 13, fontWeight: 800",
"background: P.chip, color: P.chipTx, borderRadius: 999, padding: '7px 14px', fontSize: 12.5, fontWeight: 800",
'filter chips')

# ---- 9. customer id: short reference instead of a full uuid
rep(
"<span style={styles.muted}>رقم الحساب: {c.id}</span>",
"<span style={styles.muted}>رقم الحساب: #{String(c.id).slice(0, 8)}</span>",
'customer short id')

p.write_text(t, encoding='utf-8')
print('OK:', len(done))
for d in done:
    print('  +', d)
if miss:
    print('MISS:', len(miss))
    for m in miss:
        print('  -', m)
