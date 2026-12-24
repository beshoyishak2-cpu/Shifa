const test=require('node:test');const assert=require('node:assert/strict');const fs=require('node:fs');const path=require('node:path');
const read=(p)=>fs.readFileSync(path.join(__dirname,'..',p),'utf8');
test('358 الإبلاغ عن مشكلة سطر جوه منيو الحساب تحت الدعم والمساعدة',()=>{
  const a=read('src/App.tsx');
  const support='<button className="saree-menu-row" onClick={()=>setTab(\'support\')}><span className="saree-menu-ico"><MessageCircle size={18}/></span><b>الدعم والمساعدة</b><ChevronLeft size={17} className="saree-menu-chev"/></button>';
  const row='<button className="saree-menu-row" onClick={()=>setTab(\'complaint\')}><span className="saree-menu-ico"><Bug size={18}/></span><b>الإبلاغ عن مشكلة</b><ChevronLeft size={17} className="saree-menu-chev"/></button>';
  assert.ok(a.includes(support+row),'السطر لازم يجي ملزوق ورا «الدعم والمساعدة» مباشرة');
  assert.equal((a.match(/الإبلاغ عن مشكلة/g)||[]).length,2); // صف المنيو + عنوان شاشة الشكوى (361)
  assert.ok(a.includes('Bug, Gift'),'أيقونة Bug لازم تكون في الـimport');
  assert.ok(!a.includes('saree-issue-link'),'الزرار القديم لازم يكون اتشال');
});
test('358 ستايل الزرار القديم اتشال ومفيش أثر ليه',()=>{
  const c=read('src/style.css');
  assert.ok(!c.includes('saree-issue-link'));
  assert.ok(c.includes('.link-more{position:relative}')&&c.includes('.link-more::after{'));
});
