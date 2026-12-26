// التوصيل من المتجر لو مفيش مندوب: زرار أدمن يدوي، مقفول افتراضيًا = صفر تغيير.
const test = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');

const root = path.join(__dirname, '..');
const app = fs.readFileSync(path.join(root, 'src/App.tsx'), 'utf8');
const home = fs.readFileSync(path.join(root, 'src/SareeAdminHome.tsx'), 'utf8');
const css = fs.readFileSync(path.join(root, 'src/style.css'), 'utf8');
const sql = fs.readFileSync(path.join(root, 'supabase/saree-merchant-delivery-377.sql'), 'utf8');

test('377 the admin switch reads and writes merchant_delivery_fallback, off by default', () => {
  assert.ok(app.includes("eq('key','merchant_delivery_fallback')"));
  assert.ok(app.includes("upsert({key:'merchant_delivery_fallback',value:next?'1':'0'}"));
  assert.ok(app.includes('mdFallback,setMdFallback]=useState(false)'));
  assert.ok(sql.includes("values ('merchant_delivery_fallback', '0'::jsonb)"));
});

test('377 every customer strip is gated on the switch, so off renders nothing', () => {
  assert.ok(app.includes('{mdFallback&&(()=>{const w=s3MdWord(stores.find(s=>s.id===selectedStore)?.type)'));
  assert.ok(app.includes('{mdFallback&&(()=>{const w=s3MdWord(stores.find(s=>s.id===cartStore)?.type)'));
  assert.ok(app.includes("{o.deliveryBy==='merchant'?<p className=\"s3-md-note\">"));
});

test('377 one thin line on the store page, the checkout sheet and the order card', () => {
  const line = 'مفيش مندوب متاح — {w} هيوصّل بمندوب من عنده';
  assert.ok(app.includes(line), 'store and checkout use the agreed single line');
  assert.ok(app.includes('مفيش مندوب متاح — {s3MdWord(st?.type)} هيوصّل بمندوب من عنده'), 'order card uses the agreed single line');
  assert.ok(app.includes("const s3MdWord=(t?:string)=>t==='restaurant'?'المطعم':'المتجر';"));
  assert.ok(css.includes('.s3-md-strip{display:flex;align-items:center;height:32px'));
  assert.ok(css.includes('white-space:nowrap'));
  assert.ok(!app.includes('ورسوم التوصيل بتتحسب له كاملة'), 'no second line under the strip');
});

test('377 the order carries its delivery kind and the merchant gets the handover button', () => {
  assert.ok(app.includes('courier_id,delivery_by,merchants(name)'));
  assert.ok(app.includes("deliveryBy:(o.delivery_by==='merchant'?'merchant':'courier')"));
  assert.ok(app.includes("{filter==='merchant'&&o.deliveryBy==='merchant'&&<div className=\"s3-md-strip merchant\">")||app.includes("(filter as string)==='merchant'&&o.deliveryBy==='merchant'&&<div className=\"s3-md-strip merchant\">"));
  assert.ok(app.includes("{filter==='merchant'&&o.deliveryBy==='merchant'&&o.status!=='تم التسليم'"));
});

test('377 the database tags new orders only while the switch is on', () => {
  assert.ok(sql.includes('create trigger sari3_md_tag_order_trg before insert on public.orders'));
  assert.ok(sql.includes("if v_on in ('1','true'"));
  assert.ok(sql.includes("coalesce(o.delivery_by, 'courier') <> 'merchant'"), 'courier dues skip merchant orders');
  assert.ok(sql.includes('round(r_base * r_pct / 100, 2) + coalesce(v_deliv, 0)'), 'merchant dues add the delivery fee');
  assert.ok(sql.includes("if coalesce(v_order.delivery_by, 'courier') = 'merchant' then return 0; end if;"), 'offer round skips merchant orders');
});

test('377 the admin home carries the third switch', () => {
  assert.ok(home.includes('mdFallback?: boolean; onToggleMd?: () => void;'));
  assert.ok(home.includes('التوصيل من المتجر لو مفيش مندوب'));
  assert.ok(app.includes('mdFallback={mdFallback} onToggleMd={()=>void s3SetMdFallback(!mdFallback)}'));
});

test('377 the merchant card carries the strip and the handover button', () => {
  assert.ok(app.includes("{o.deliveryBy==='merchant'&&<div className=\"s3-md-strip\"><span>مفيش مندوب متاح — وصّل انت</span></div>}"), 'card strip');
  assert.ok(app.includes("const primaryOf=(o:Order)=>{if(o.deliveryBy==='merchant'&&o.status!=='تم التسليم'&&o.status!=='ملغي')return <button className=\"s3mo-pri\""), 'handover replaces request-courier');
  assert.ok(sql.includes("elsif v_is_merchant and coalesce(v_order.delivery_by,'courier') = 'merchant' and p_next_status = 'delivered'"), 'merchant may close its own merchant order');
});
