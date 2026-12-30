#!/usr/bin/env python3
"""525: empty states for admin lists + show names instead of raw ids (settlements / wallets)."""
import pathlib, re, sys

p = pathlib.Path('src/SareeOperationsPanel.tsx')
t = p.read_text(encoding='utf-8')
changed = []

def rep(old, new, label, count=1):
    global t
    if new in t:
        print('skip (already applied):', label)
        return
    if old not in t:
        print('MISS:', label)
        return
    t = t.replace(old, new, count)
    changed.append(label)

# 1) cap records the filtered length so a list can show an empty note
rep(
    "  const cap = (key: string, arr: Row[]) => (showAll[key] ? arr : arr.slice(0, 50));",
    "  const s3ListLen: Record<string, number> = {};\n"
    "  const cap = (key: string, arr: Row[]) => { s3ListLen[key] = arr.length; return showAll[key] ? arr : arr.slice(0, 50); };\n"
    "  const listEmpty = (key: string, text: string) => (s3ListLen[key] === 0 ? <div style={{ background: P.card, border: '1px dashed ' + P.line, borderRadius: 14, padding: 14, color: P.sub, fontSize: 13, textAlign: 'center' }}>{text}</div> : null);",
    'cap + listEmpty helper')

# 2) empty notes before the "more" button of each list screen
for key, text, more in [
    ('orders', 'مفيش طلبات مطابقة للفلتر.', "{moreBtn('orders',adminOrders)}"),
    ('customers', 'مفيش عملاء مطابقين للبحث.', "{moreBtn('customers',adminCustomers)}"),
    ('merchants', 'مفيش تجار مطابقين للبحث.', "{moreBtn('merchants',adminMerchants)}"),
    ('products', 'مفيش منتجات مطابقة للبحث.', "{moreBtn('products',adminProducts)}"),
    ('wallets', 'مفيش محافظ عملاء لسه.', "{moreBtn('wallets',adminWallets)}"),
]:
    rep(more, "{listEmpty('" + key + "','" + text + "')}" + more, 'empty note: ' + key)

# 3) settlements: empty note + driver name instead of raw id
rep(
    "{settlements.map(s => <article style={styles.card} key={s.id}><b>{money(s.amount)}</b><span>المندوب: {s.courier_id}</span>",
    "{settlements.length === 0 && <div style={{ background: P.card, border: '1px dashed ' + P.line, borderRadius: 14, padding: 14, color: P.sub, fontSize: 13, textAlign: 'center' }}>مفيش طلبات توريد مستنية.</div>}"
    "{settlements.map(s => <article style={styles.card} key={s.id}><b>{money(s.amount)}</b><span>المندوب: {adminDrivers.find((d: any) => d.id === s.courier_id || d.courier_id === s.courier_id || d.user_id === s.courier_id)?.full_name || 'مندوب'}</span>",
    'settlements: empty + driver name')

# 4) wallets: customer name, no raw uuid fallback
rep(
    "adminCustomers.find(c=>c.id===w.customer_id)?.full_name || w.customer_id",
    "adminCustomers.find(c=>c.id===w.customer_id)?.full_name || 'عميل بدون اسم'",
    'wallets: name fallback')

if not changed:
    print('nothing to do')
p.write_text(t, encoding='utf-8')
print('applied:', changed)
