const test=require('node:test');const assert=require('node:assert/strict');const fs=require('node:fs');const path=require('node:path');
const read=(p)=>fs.readFileSync(path.join(__dirname,'..',p),'utf8');
test('355 شاشة عناويني مربوطة ببند الحساب وبتستخدم نفس منطق الحذف والافتراضي',()=>{
  const a=read('src/App.tsx'),s=read('src/SareeAddresses.tsx');
  assert.ok(a.includes("import SareeAddresses from './SareeAddresses'")&&a.includes("setModal('addresses')")&&a.includes("<SareeAddresses onClose={()=>setModal('')}"));
  assert.ok(s.includes("from('customer_addresses')")&&s.includes('saree_delete_addresses')&&s.includes('saree_set_default_address'));
  assert.ok(s.includes('is_default')&&s.includes('archived_at'));
  assert.ok(s.includes("'saree3:address-selected'")&&s.includes("'saree3:selected-address'"));
  for(const k of ['المنزل','العمل','عنوان آخر'])assert.ok(s.includes(k));
  for(const f of ['نوع العنوان','المنطقة / القرية','الشارع ورقم المنزل','الدور / الشقة','علامة مميزة','حدد مكانك على الخريطة','خليه العنوان الافتراضي','حفظ العنوان'])assert.ok(s.includes(f));
  assert.ok(s.includes('SareeMapPick')&&s.includes('إضافة عنوان')&&s.includes('تعديل')&&s.includes('حذف'));
  assert.ok(!/ملوي/.test(a+s));
});
test('355 ستايل الشاشة موجود في الوضعين',()=>{
  const c=read('src/style.css');
  for(const cls of ['.s3ad-screen','.s3ad-card.def','.s3ad-add','.s3ad-sheet','.s3ad-sw.on','.dark .s3ad-screen'])assert.ok(c.includes(cls),cls);
});
