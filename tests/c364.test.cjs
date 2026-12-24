const test=require('node:test');const assert=require('node:assert/strict');const fs=require('node:fs');const path=require('node:path');
const read=(p)=>fs.readFileSync(path.join(__dirname,'..',p),'utf8');
test('364 مفيش زرار «تحديث» في صفحات الأدمن والتحديث بالسحب',()=>{
  const a=read('src/App.tsx');
  assert.ok(!a.includes('>تحديث</button>'),'مفيش زرار تحديث نصي');
  assert.ok(a.includes("role!=='admin'")&&a.includes('onSoftRefresh(()=>{setAdminTick'),'صفحات الأدمن مسجلة في السحب لتحت');
  assert.ok(a.includes("if(tab==='complaints')jobs.push(loadTickets()"),'الشكاوى بتتحدث بالسحب');
  assert.ok(a.includes("key={'s3ads-'+adminTick}"),'الإعلانات بتتعاد تركيبها');
  assert.ok(a.includes("key={'s3set-'+adminTick}"),'الإعدادات بتتعاد تركيبها');
  assert.ok(a.includes("key={'s3cities-'+adminTick}"),'المناطق بتتعاد تركيبها');
  assert.ok(a.includes("key={'s3docs-'+adminTick}"),'الأطباء بيتعاد تركيبهم');
});
