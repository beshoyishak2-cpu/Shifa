import io
def rd(p): return io.open(p, encoding='utf-8').read()
s = rd('src/App.tsx')
old = "<select value={u.role} onChange={e=>void setAdminUserRole(u.id,e.target.value as Role)}>"
assert s.count(old) == 1, 'role select anchor'
new = "<select value={u.role} disabled={u.role==='admin'&&(u.id===currentUserId||adminUsers.filter(x=>x.role==='admin').length<2)} onChange={e=>void setAdminUserRole(u.id,e.target.value as Role)}>"
s = s.replace(old, new)
io.open('src/App.tsx', 'w', encoding='utf-8').write(s)
print('patch-admin-guard-315 applied ok')

# ---- generic error messages (no table/policy names shown to users) ----
import re
s = rd('src/App.tsx')
s, n = re.subn(r"(notify\('[^'\n]*?): '\+(error|e|r)\.message\)", r"\1. '+sareeErr(\2))", s)
assert n >= 15, n
anchor = "const SAREE_LOGO_SRC"
assert s.count(anchor) == 1
helper = ("const sareeErr=(x:any)=>{const m=String(x?.message||'');"
          "if(/last administrator/i.test(m))return 'لا يمكن إزالة آخر أدمن';"
          "if(/own role/i.test(m))return 'لا يمكنك تغيير صلاحية حسابك';"
          "if(/row-level security|permission|not authorized|JWT/i.test(m))return 'ليس لديك صلاحية لهذا الإجراء';"
          "return 'حاول مرة أخرى بعد قليل'};\n")
s = s.replace(anchor, helper + anchor, 1)
io.open('src/App.tsx', 'w', encoding='utf-8').write(s)
print('error-cleanup applied', n)

# ---- signed-in admin/merchant/driver must land on their own start tab, not the blank customer home ----
s = rd('src/App.tsx')
old = "if(profile.data?.role)setRole(profile.data.role as Role);"
assert s.count(old) == 1, 'role hydrate anchor'
s = s.replace(old, "if(profile.data?.role){setRole(profile.data.role as Role);setTabState(profile.data.role==='customer'?'home':'overview');setTabHistory([]);}")
io.open('src/App.tsx', 'w', encoding='utf-8').write(s)
print('role start tab applied')
