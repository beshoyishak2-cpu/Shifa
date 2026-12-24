const test=require('node:test');const assert=require('node:assert/strict');const fs=require('node:fs');const path=require('node:path');
const read=(p)=>fs.readFileSync(path.join(__dirname,'..',p),'utf8');
test('362 شاشة شكاوى العملاء موجودة في تبويبات الأدمن',()=>{
  const a=read('src/App.tsx');
  assert.ok(/admin:\[[^\]]*'complaints'[^\]]*\]/.test(a),'تبويب الشكاوى في تابات الأدمن');
  assert.ok(a.includes("['complaints','الشكاوى',MessageCircle]"),'زرار الشكاوى في شريط الأدمن');
  assert.ok(a.includes("tab==='complaints'"),'شاشة الشكاوى');
  assert.ok(a.includes("from('support_tickets')"),'بتقرأ من جدول الشكاوى');
  assert.ok(a.includes('admin_reply')&&a.includes('replied_at'),'الرد بيتحفظ في admin_reply');
});
test('362 استعلام طلبات المندوب مقيّد بطلباته والمتاح',()=>{
  const a=read('src/App.tsx');
  assert.ok(a.includes("courier_id.eq.${currentUserId}"),'فلتر المندوب');
  assert.ok(a.includes("status.eq.ready_for_pickup"),'الطلبات المتاحة');
  assert.ok(a.includes("role==='merchant'&&merchantIds.length"),'فلتر التاجر');
});
test('362 ستايل كروت الشكاوى موجود',()=>{
  const c=read('src/style.css');
  assert.ok(c.includes('.saree-admin-ticket{'));
  assert.ok(c.includes('.saree-admin-ticket-reply textarea'));
});
