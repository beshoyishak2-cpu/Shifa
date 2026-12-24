const test=require('node:test');const assert=require('node:assert/strict');const fs=require('node:fs');const path=require('node:path');
const read=(p)=>fs.readFileSync(path.join(__dirname,'..',p),'utf8');
test('360 إصلاح الشاشات الفاضية: ندفة إعادة رسم + رجوع من الخلفية + إعادة تركيب',()=>{
  const a=read('src/App.tsx');
  assert.ok(a.includes('function sareeForceRepaint()'));
  assert.ok(a.includes("addListener('appStateChange'"));
  assert.ok(a.includes("document.addEventListener('visibilitychange',onVis)"));
  assert.ok(a.includes('setContentKey(k=>k+1)'));
  assert.ok(a.includes('<main key={contentKey}>'));
  assert.ok(a.includes('<SareeContentBoundary onRetry='));
  assert.ok(a.includes('class SareeContentBoundary extends Component'));
  assert.ok(a.includes('تعذر عرض الشاشة'));
  assert.ok(a.includes('healRef.current<2'),'المتفرج لازم يعيد التركيب أوتوماتيك مرة قبل الرسالة');
  assert.ok(a.includes('الصفحة دي ما ظهرتش'));
});
test('360 ستايل ندفة إعادة الرسم موجود',()=>{
  const c=read('src/style.css');
  assert.ok(c.includes('.app.s3-repaint main{will-change:transform;opacity:.999}'));
});
