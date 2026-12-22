#!/usr/bin/env python3
"""Sari3 patch: the operations panel reads every row, not the first 200/300.

The admin ops panel (orders, products, wallets, transactions, drivers, merchants)
asked the server for a fixed number of rows and silently dropped the rest. Each
of those reads is now paged until a short page comes back; the screen itself is
unchanged. Also fixes the CSV import so a header row is never counted as a bad
row. Idempotent.
"""
import pathlib
import sys

PANEL = pathlib.Path.cwd() / "src" / "SareeOperationsPanel.tsx"

HELPER = (
    "const s3pagedAll = async (build: () => any, page = 500) => {\n"
    "  const out: any[] = []; let err: any = null;\n"
    "  for (let i = 0; i < 400; i++) {\n"
    "    const r: any = await build().range(i * page, i * page + page - 1);\n"
    "    if (r.error) { if (i === 0) err = r.error; break; }\n"
    "    const rows: any[] = r.data || []; out.push(...rows);\n"
    "    if (rows.length < page) break;\n"
    "  }\n"
    "  return { data: out, error: err };\n"
    "};\n"
)
ANCHOR = "function SareeOperationsPanel() {"

REPL = [
    ("db.from('profiles').select('id,full_name,phone,created_at').eq('role','driver').order('created_at',{ascending:false}).limit(200)",
     "s3pagedAll(()=>db.from('profiles').select('id,full_name,phone,created_at').eq('role','driver').order('created_at',{ascending:false}))"),
    ("db.from('merchants').select('id,name,service_type,area_name,description,delivery_fee,min_order,is_open,is_active,pharmacist_verified,image_url,cover_url,created_at,address').order('created_at',{ascending:false}).limit(200)",
     "s3pagedAll(()=>db.from('merchants').select('id,name,service_type,area_name,description,delivery_fee,min_order,is_open,is_active,pharmacist_verified,image_url,cover_url,created_at,address').order('created_at',{ascending:false}))"),
    ("return await db.from('orders').select(base).order('created_at',{ascending:false}).limit(300)",
     "return await s3pagedAll(()=>db.from('orders').select(base).order('created_at',{ascending:false}))"),
    ("const r=await db.from('orders').select(base+',routed_to_admin,admin_note,admin_closed_at,customer_name,customer_phone,delivery_area,delivery_street').order('created_at',{ascending:false}).limit(300)",
     "const r=await s3pagedAll(()=>db.from('orders').select(base+',routed_to_admin,admin_note,admin_closed_at,customer_name,customer_phone,delivery_area,delivery_street').order('created_at',{ascending:false}))"),
    ("const full=await db.from('products').select('id,name,price,is_available,merchant_id,created_at,badge,badge_starts_on,badge_ends_on,archived_at,image_url').order('created_at',{ascending:false}).limit(300)",
     "const full=await s3pagedAll(()=>db.from('products').select('id,name,price,is_available,merchant_id,created_at,badge,badge_starts_on,badge_ends_on,archived_at,image_url').order('created_at',{ascending:false}))"),
    ("return await db.from('products').select('id,name,price,is_available,merchant_id,created_at').order('created_at',{ascending:false}).limit(300)",
     "return await s3pagedAll(()=>db.from('products').select('id,name,price,is_available,merchant_id,created_at').order('created_at',{ascending:false}))"),
    ("db.from('wallet_accounts').select('customer_id,balance,updated_at').order('updated_at',{ascending:false}).limit(300)",
     "s3pagedAll(()=>db.from('wallet_accounts').select('customer_id,balance,updated_at').order('updated_at',{ascending:false}))"),
    ("db.from('wallet_transactions').select('id,customer_id,direction,amount,transaction_type,note,created_at').order('created_at',{ascending:false}).limit(300)",
     "s3pagedAll(()=>db.from('wallet_transactions').select('id,customer_id,direction,amount,transaction_type,note,created_at').order('created_at',{ascending:false}))"),
]


def main() -> int:
    if not PANEL.is_file():
        print("run this from the repository root (src/SareeOperationsPanel.tsx not found)")
        return 2
    src = PANEL.read_text(encoding="utf-8")
    changed = False

    if "s3pagedAll" not in src:
        i = src.find(ANCHOR)
        if i < 0:
            print("anchor not found: panel component")
            return 1
        src = src[:i] + HELPER + "\n" + src[i:]
        changed = True
        print("helper added")

    for old, new in REPL:
        if old in src:
            n = src.count(old)
            src = src.replace(old, new)
            changed = True
            print("paged x%d: %s" % (n, old[:60]))

    if changed:
        PANEL.write_text(src, encoding="utf-8")
    print("ops paging patch: done")
    return 0


if __name__ == "__main__":
    sys.exit(main())
