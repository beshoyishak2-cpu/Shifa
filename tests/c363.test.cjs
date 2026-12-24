const test=require('node:test');const assert=require('node:assert/strict');const fs=require('node:fs');const path=require('node:path');
const read=(p)=>fs.readFileSync(path.join(__dirname,'..',p),'utf8');
test('363 إشعار الشكوى بيفتح تبويب الشكاوى مش صفحة الإشعارات',()=>{
  const a=read('src/App.tsx');
  assert.ok(a.includes('isTicketNotif'),'دالة التعرف على إشعارات الشكاوى');
  assert.ok(a.includes("window.dispatchEvent(new Event('saree3:open-complaints'))"),'توجيه إشعار الشكوى');
  assert.ok(a.includes("setTab('complaints')"),'الأدمن بيروح تبويب الشكاوى');
  const openNotif=a.slice(a.indexOf('const openNotif='),a.indexOf('const openNotif=')+320);
  assert.ok(openNotif.includes('isTicketNotif'),'الفحص قبل مسار الطلبات');
});
test('363 إشعار الموبايل بيمرّر بيانات الإشعار',()=>{
  const m=read('src/lib/mobile.ts');
  assert.ok(m.includes('handler(String(id || \'\'), data)'),'البيانات بتوصل للـhandler');
  assert.ok(m.includes('data.kind'),'بيانات الإشعار متاحة للتوجيه');
});
test('363 صف الإشعار قابل للضغط لو شكوى',()=>{
  const a=read('src/App.tsx');
  assert.ok(a.includes('(n.order_id||isTicketNotif(n))'),'الصف بيبقى زرار');
});
