#!/usr/bin/env python3
"""529: شاشة «هاات صاحبك» — الرسائل بقت صحيحة.

قبل كده أي خطأ في نداء saree_my_referral كان بيطلع «الميزة دي محتاجة سكريبت الإحالة»،
وده كان بيحصل للزائر (permission denied) رغم إن السكريبت موجود وشغال.
دلوقتي:
- مش مسجل دخول (42501 / not_signed_in) → رسالة تسجيل الدخول.
- الدالة مش موجودة فعلًا (42883 / schema cache) → رسالة السكريبت.
- أي خطأ تاني → رسالة مؤقتة مع إعادة محاولة.
"""
import pathlib, shutil

p = pathlib.Path('app-overlay/SareeReferral.tsx')
t = p.read_text(encoding='utf-8')
done, miss = [], []

def rep(old, new, label):
    global t
    if new in t:
        done.append(label + ' (already)')
        return
    if old not in t:
        miss.append(label)
        return
    t = t.replace(old, new, 1)
    done.append(label)

# 1) حالات إضافية
rep(
"  const [info, setInfo] = useState<Info | null>(null);\n  const [code, setCode] = useState('');",
"  const [info, setInfo] = useState<Info | null>(null);\n  const [needLogin, setNeedLogin] = useState(false);\n  const [loadErr, setLoadErr] = useState('');\n  const [code, setCode] = useState('');",
'states')

# 2) تصنيف الخطأ بدل ما كل خطأ يبقى «محتاج سكريبت»
rep(
"    const { data, error } = await supabase.rpc('saree_my_referral');\n    if (error) { setNeedSql(true); return; }\n    setNeedSql(false);",
"    const { data, error } = await supabase.rpc('saree_my_referral');\n"
"    if (error) {\n"
"      const msg = String((error as any)?.message || '');\n"
"      const code = String((error as any)?.code || '');\n"
"      if (code === '42501' || /not_signed_in|permission denied|jwt/i.test(msg)) { setNeedLogin(true); setNeedSql(false); setLoadErr(''); return; }\n"
"      if (code === '42883' || /does not exist|schema cache|could not find the function/i.test(msg)) { setNeedSql(true); setNeedLogin(false); setLoadErr(''); return; }\n"
"      setLoadErr(msg || 'تعذر تحميل الإحالة'); setNeedSql(false); setNeedLogin(false); return;\n"
"    }\n"
"    setNeedSql(false); setNeedLogin(false); setLoadErr('');",
'error classification')

# 3) شاشات الحالة
rep(
"""  if (needSql) {
    return <section className="panel"><h2>هاات صاحبك</h2><p className="muted">الميزة دي محتاجة سكريبت الإحالة يتشغّل في قاعدة البيانات الأول.</p></section>;
  }""",
"""  if (needLogin) {
    return <section className="panel" dir="rtl"><h2>هاات صاحبك</h2><p className="muted">سجّل دخولك الأول عشان يبقى ليك كود إحالة خاص بيك، وتقدر تكتب كود صاحبك.</p><p className="muted">الدخول من القائمة الجانبية ← «تسجيل الدخول».</p></section>;
  }
  if (needSql) {
    return <section className="panel"><h2>هاات صاحبك</h2><p className="muted">الميزة دي محتاجة سكريبت الإحالة يتشغّل في قاعدة البيانات الأول.</p></section>;
  }
  if (loadErr) {
    return <section className="panel" dir="rtl"><h2>هاات صاحبك</h2><p className="muted">مش قادرين نحمّل بيانات الإحالة دلوقتي. جرّب تاني بعد شوية.</p><button type="button" className="primary" onClick={() => { setLoadErr(''); void load(); }}>جرّب تاني</button></section>;
  }""",
'status screens')

p.write_text(t, encoding='utf-8')
shutil.copyfile('app-overlay/SareeReferral.tsx', 'src/SareeReferral.tsx')
print('applied:', done)
if miss:
    print('MISS:', miss)
