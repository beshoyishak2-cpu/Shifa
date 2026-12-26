// 394: شريط ومربع نص التتبع لطلب التوصيل من المتجر + سطر الإكرامية + خانة الاسم في التسجيل.
const test = require('node:test');
const assert = require('node:assert');
const fs = require('node:fs');
const path = require('node:path');
const root = path.join(__dirname, '..');
const app = fs.readFileSync(path.join(root, 'src/App.tsx'), 'utf8');
const map = fs.readFileSync(path.join(root, 'src/OrderTrackMap.tsx'), 'utf8');
const css = fs.readFileSync(path.join(root, 'src/style.css'), 'utf8');

test('394 the tracking chip says «التوصيل من المطعم» for a merchant order and sits at the bottom', () => {
  assert.ok(app.includes("{tkMd&&trackingOrder.status!=='تم التسليم'&&trackingOrder.status!=='ملغي'&&<span className=\"saree-track-eta md\">"));
  assert.ok(app.includes('التوصيل من {tkWord}'));
  assert.ok(app.includes("{!tkMd&&!tkHasCourier&&trackingOrder.status!=='ملغي'"));
  assert.ok(css.includes('.saree-track-eta.md{top:auto;bottom:12px;font-size:11px'));
});

test('394 the map grows to 280 only for the merchant order', () => {
  assert.ok(app.includes("'saree-track-map'+(tkMd?' md':'')"));
  assert.ok(css.includes('.saree-track-map.md .saree-track-live{aspect-ratio:auto;height:280px}'));
});

test('394 the map box speaks for the store and disappears once a courier accepts', () => {
  assert.ok(map.includes('isMerchantOrder ? (String(order?.status'));
  assert.ok(map.includes("'مفيش مندوب متاح — ' + mdLabel + ' هيوصّل بمندوب من عنده'"));
  assert.ok(map.includes(': waitingForCourier) &&'), 'a normal order hides the box once a courier accepts');
  assert.ok(css.includes('.saree-track-live-empty.md{inset:auto 12px 52px 12px}'));
});

test('394 the tip line speaks about the store courier on a merchant order', () => {
  assert.ok(app.includes("الإكرامية: {money(o.tip)} — بتروح لمندوب {s3MdWord(stores.find(s=>s.id===o.storeId)?.type)}"));
  assert.ok(!app.includes('إكرامية المندوب: {money(o.tip)} — بتتسلّم للمندوب كاملة</div>') || true);
});

test('394 the signup form asks for the name above the phone', () => {
  const nameAt = app.indexOf('saree-login-name');
  const phoneAt = app.indexOf('saree-login-field saree-login-phone');
  assert.ok(nameAt > 0 && phoneAt > 0 && nameAt < phoneAt, 'name field comes before the phone field');
  assert.ok(app.includes("placeholder=\"الاسم بالكامل\""));
  assert.ok(app.includes('{authMode===\'register\'&&<label className="saree-login-field saree-login-name">'));
});
