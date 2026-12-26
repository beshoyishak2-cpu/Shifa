const test=require('node:test');const assert=require('node:assert/strict');const fs=require('node:fs');const path=require('node:path');
const read=(p)=>fs.readFileSync(path.join(__dirname,'..',p),'utf8');
test('361 «الإبلاغ عن مشكلة» بيفتح نموذج شكوى مش السجل التقني',()=>{
  const a=read('src/App.tsx');
  assert.ok(a.includes("setTab('complaint')"),'صف الإبلاغ لازم يفتح تبويب الشكوى');
  assert.ok(!a.includes("onClick={()=>setTab('issue-log')}"),'مفيش صف بيفتح السجل التقني للعميل');
  assert.ok(a.includes("tab==='complaint'")&&a.includes('إرسال الشكوى'),'شاشة الشكوى وزرار الإرسال موجودين');
  assert.ok(a.includes("from('support_tickets')"),'الشكوى بتروح لنفس جدول support_tickets');
});
test('361 السجل التقني (تشخيص التشغيل) مش في مسار العميل',()=>{
  const a=read('src/App.tsx');
  assert.ok(a.includes("{tab==='issue-log'&&role!=='customer'"),'شاشة السجل محجوبة عن العميل');
  const tabs=(a.match(/customer:\[[^\]]*\]/)||[''])[0];
  assert.ok(tabs.includes("'complaint'")&&!tabs.includes("'issue-log'"),'تابات العميل فيها الشكوى ومفيهاش السجل التقني');
});
test('361 الزائر بيشوف «زائر · لسه مسجلش الدخول» بدل «عميل تجريبي»',()=>{
  const a=read('src/App.tsx');
  const head=(a.match(/saree-profile-head[\s\S]{0,400}/)||[''])[0];
  assert.ok(head.includes("'زائر'"),'رأس البروفايل بيعرض «زائر»');
  assert.ok(head.includes('لسه مسجلش الدخول'),'وبيقول إنه مش مسجل الدخول');
  assert.ok(head.includes('(signedInPhone||currentUserId)?'),'البيانات الحقيقية بتظهر بس بعد تسجيل الدخول');
});
test('361 نداء saree_expire_offers محمي بجلسة (كان 401 على كل تحميل)',()=>{
  const o=read('src/SareeOffers.tsx');
  assert.ok(o.includes("auth.getSession()"),'بنتأكد من الجلسة قبل النداء');
  assert.ok(!/try \{ await supabase!\.rpc\('saree_expire_offers'\); \}/.test(o),'النداء القديم غير المحمي اتشال');
});
test('361 عزل اتجاه النصوص اللاتينية + حالة الزائر في شاشة العناوين',()=>{
  const c=read('src/style.css');
  assert.ok(c.includes('.s3-ltr{unicode-bidi:isolate;direction:ltr'),'كلاس عزل الاتجاه موجود');
  const d=read('src/SareeAddresses.tsx');
  assert.ok(d.includes("!signedIn ? 'مش مسجل الدخول'"),'شاشة العناوين بتقول للزائر إنه مش مسجل');
});
