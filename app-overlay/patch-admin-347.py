#!/usr/bin/env python3
"""Sari3 patch: admin lists read every row, not the first 500.

The admin screen (users, merchants, couriers, doctors) asked the server for 500
rows per list and stopped there — past 500 the rest simply never appeared, with
no error. This pages each list in 500-row pages until a short page comes back,
so every row is read. Nothing about the screen changes. Idempotent.
"""
import pathlib
import sys

APP = pathlib.Path.cwd() / "src" / "App.tsx"

HELPER = (
    "const s3pagedRows=async(build:()=>any)=>{const out:any[]=[];const PAGE=500;let firstErr:any=null;"
    "for(let i=0;i<400;i++){const r:any=await build().range(i*PAGE,i*PAGE+PAGE-1);"
    "if(r.error){if(i===0)firstErr=r.error;break;}const rows:any[]=r.data||[];out.push(...rows);"
    "if(rows.length<PAGE)break;}return {data:out,error:firstErr}};\n"
)
ANCHOR = "const S3P_FULL="

P1 = "supabase!.from('profiles').select('id,full_name,phone,role').order('created_at',{ascending:false}).limit(500)"
P1_NEW = "s3pagedRows(()=>supabase!.from('profiles').select('id,full_name,phone,role').order('created_at',{ascending:false}))"
P2 = "supabase!.from('merchants').select('id,name,service_type,is_active,is_open,pharmacist_verified').order('name').limit(500)"
P2_NEW = "s3pagedRows(()=>supabase!.from('merchants').select('id,name,service_type,is_active,is_open,pharmacist_verified').order('name').order('id'))"
P3 = "supabase!.from('courier_profiles').select('user_id,is_verified,is_available,vehicle_plate').limit(500)"
P3_NEW = "s3pagedRows(()=>supabase!.from('courier_profiles').select('user_id,is_verified,is_available,vehicle_plate').order('user_id'))"
P4 = "supabase!.from('medical_providers').select('id,full_name,specialty,address,phone,working_days,is_active').order('full_name').limit(500)"
P4_NEW = "s3pagedRows(()=>supabase!.from('medical_providers').select('id,full_name,specialty,address,phone,working_days,is_active').order('full_name').order('id'))"
P5 = "sb.from('profiles').select('id,full_name,phone,role').order('created_at',{ascending:false}).limit(500)"
P5_NEW = "s3pagedRows(()=>sb.from('profiles').select('id,full_name,phone,role').order('created_at',{ascending:false}))"


def main() -> int:
    if not APP.is_file():
        print("run this from the repository root (src/App.tsx not found)")
        return 2
    app = APP.read_text(encoding="utf-8")
    changed = False

    if "s3pagedRows" not in app:
        i = app.find(ANCHOR)
        if i < 0:
            print("anchor not found: helpers")
            return 1
        app = app[:i] + HELPER + app[i:]
        changed = True
        print("helper added")

    for old, new, label in ((P1, P1_NEW, "admin users"), (P2, P2_NEW, "admin merchants"),
                            (P3, P3_NEW, "couriers"), (P4, P4_NEW, "doctors"),
                            (P5, P5_NEW, "admin users poll")):
        if old in app:
            n = app.count(old)
            app = app.replace(old, new)
            changed = True
            print("paged: %s x%d" % (label, n))

    if changed:
        APP.write_text(app, encoding="utf-8")
    print("admin paging patch: done")
    return 0


if __name__ == "__main__":
    sys.exit(main())
