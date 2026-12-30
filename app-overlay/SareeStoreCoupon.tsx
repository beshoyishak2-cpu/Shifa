import { useEffect, useState } from 'react';
import { supabase } from './lib/supabase';

// كوبون المتجر: التاجر بيعمله بنفسه، والخصم على المنتجات بس (مش التوصيل)، والتاجر هو اللي بيدفع الخصم.
// كل الحساب النهائي على السيرفر (saree_apply_store_coupon) — اللي هنا معاينة بس.
// الألوان كلها من متغيرات التطبيق (فاتح/داكن) عشان الشاشة تتغير مع الوضع.

export type StoreCoupon = { code: string; kind: 'percent' | 'amount'; value: number; min_subtotal: number };

export function couponDiscount(c: StoreCoupon | null, subtotal: number): number {
  if (!c || subtotal <= 0) return 0;
  if (subtotal < Number(c.min_subtotal || 0)) return 0;
  const raw = c.kind === 'percent' ? Math.round(subtotal * Number(c.value || 0)) / 100 : Number(c.value || 0);
  return Math.round(Math.min(raw, subtotal) * 100) / 100;
}

export function SareeStoreCouponBox({ merchantId, subtotal, value, onChange }: {
  merchantId: string;
  subtotal: number;
  value: StoreCoupon | null;
  onChange: (c: StoreCoupon | null) => void;
}) {
  const [offer, setOffer] = useState<StoreCoupon | null>(null);
  const [code, setCode] = useState('');
  const [msg, setMsg] = useState('');

  useEffect(() => {
    if (!supabase || !merchantId) return;
    let alive = true;
    void supabase.rpc('saree_store_coupon_public', { p_merchant: merchantId }).then(({ data, error }) => {
      if (!alive || error || !data) return;
      const r: any = data;
      if (r.ok) setOffer({ code: String(r.code || ''), kind: r.kind === 'amount' ? 'amount' : 'percent', value: Number(r.value || 0), min_subtotal: Number(r.min_subtotal || 0) });
    }, () => null);
    return () => { alive = false; };
  }, [merchantId]);

  const apply = () => {
    const want = code.trim().toUpperCase();
    if (!want) return;
    if (offer && want === offer.code) {
      if (subtotal < offer.min_subtotal) { setMsg('الكود بيشتغل على طلب ' + offer.min_subtotal + ' جنيه وأكتر'); return; }
      onChange(offer);
      setMsg('');
      return;
    }
    setMsg('الكود ده مش على المتجر ده');
  };

  const discount = couponDiscount(value, subtotal);
  if (!offer && !value) return null;

  return (
    <div className="s3c-box">
      {offer && (
        <div className="s3c-head">
          <b>كوبون المتجر: {offer.code}</b>
          <small>
            {offer.kind === 'percent' ? 'خصم ' + offer.value + '% على المنتجات' : 'خصم ' + offer.value + ' جنيه على المنتجات'}
            {offer.min_subtotal > 0 ? ' · أقل قيمة للطلب ' + offer.min_subtotal + ' جنيه' : ''}
          </small>
        </div>
      )}
      {value ? (
        <div className="s3c-ok">
          <span>✓ الكود {value.code} هيتطبق · خصم {discount} جنيه من المنتجات</span>
          <button type="button" className="s3c-link" onClick={() => { onChange(null); setCode(''); setMsg(''); }}>إلغاء</button>
        </div>
      ) : (
        <div className="s3c-row">
          <input value={code} onChange={(e) => setCode(e.target.value.toUpperCase())} placeholder="اكتب كود المتجر" dir="ltr" aria-label="كود المتجر" />
          <button type="button" className="outline" onClick={apply} disabled={!code.trim()}>تطبيق</button>
        </div>
      )}
      {msg && <div className="s3c-err">{msg}</div>}
      <div className="s3c-hint">الخصم على المنتجات بس، والتوصيل زي ما هو.</div>
    </div>
  );
}

// 520: كارت «كود الخصم» الواحد في إتمام الطلب — بدل كارتين خوخي.
// كارت محايد واحد: أيقونة + «كود الخصم» + شارة «من المتجر»، وسطر بيقول الخصم
// وأقل قيمة طلب، وخانة كتابة وزرار برتقالي واحد «تطبيق».
// الكود الواحد بيفتح الاتنين: كود المتجر الأول، وبعده كود سريع (كوبون المنصة).
// لو الاتنين اشتغلوا، كل واحد بيظهر في سطر جوه نفس الكارت مع «إلغاء».
export function SareeCouponCard({ merchantId, subtotal, coupon, onCoupon, storeCoupon, onStoreCoupon }: {
  merchantId: string;
  subtotal: number;
  coupon: { code: string; discount: number } | null;
  onCoupon: (v: { code: string; discount: number } | null) => void;
  storeCoupon: StoreCoupon | null;
  onStoreCoupon: (c: StoreCoupon | null) => void;
}) {
  const [offer, setOffer] = useState<StoreCoupon | null>(null);
  const [platformOn, setPlatformOn] = useState(false);
  const [code, setCode] = useState('');
  const [msg, setMsg] = useState('');
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    if (!supabase) return;
    let alive = true;
    void supabase.rpc('saree_coupon_enabled').then(({ data }) => { if (alive) setPlatformOn(data === true); }, () => null);
    if (merchantId) {
      void supabase.rpc('saree_store_coupon_public', { p_merchant: merchantId }).then(({ data, error }) => {
        if (!alive || error || !data) return;
        const r: any = data;
        if (r.ok) setOffer({ code: String(r.code || ''), kind: r.kind === 'amount' ? 'amount' : 'percent', value: Number(r.value || 0), min_subtotal: Number(r.min_subtotal || 0) });
      }, () => null);
    }
    return () => { alive = false; };
  }, [merchantId]);

  const storeApplied = storeCoupon ? couponDiscount(storeCoupon, subtotal) : 0;
  const platformApplied = coupon ? Math.min(Number(coupon.discount || 0), subtotal) : 0;
  const canType = (!!offer || platformOn) && !(storeCoupon && coupon);

  const apply = async () => {
    const want = code.trim().toUpperCase();
    if (!want || busy) return;
    setBusy(true); setMsg('');
    try {
      if (offer && want === offer.code) {
        if (subtotal < Number(offer.min_subtotal || 0)) { setMsg('الكود بيشتغل على طلب ' + offer.min_subtotal + ' جنيه وأكتر'); return; }
        onStoreCoupon(offer); setCode(''); return;
      }
      if (platformOn && supabase) {
        const { data, error } = await supabase.rpc('saree_coupon_check', { p_code: code.trim(), p_subtotal: subtotal });
        if (error) { setMsg('تعذر التحقق من الكود'); return; }
        const r: any = data || {};
        if (r.ok) { onCoupon({ code: code.trim(), discount: Number(r.discount || 0) }); setCode(''); return; }
        setMsg(String(r.message || 'الكود مش صح'));
        return;
      }
      setMsg(offer ? 'الكود ده مش على المتجر ده' : 'الكود مش صح');
    } finally { setBusy(false); }
  };

  if (!offer && !platformOn && !storeCoupon && !coupon) return null;

  return (
    <div className="s3cp">
      <div className="s3cp-top">
        <span className="s3cp-ico">
          <svg width={17} height={17} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.9" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d="M20.6 12.6 12.6 20.6a2 2 0 0 1-2.8 0l-6.4-6.4A2 2 0 0 1 3 12.8V5a2 2 0 0 1 2-2h7.8a2 2 0 0 1 1.4.6l6.4 6.4a2 2 0 0 1 0 2.6Z" /><circle cx="8" cy="8" r="1.3" /></svg>
        </span>
        <b>كود الخصم</b>
        <span className="s3cp-tag">{offer ? 'من المتجر' : 'من سريع'}</span>
      </div>
      {offer && (
        <div className="s3cp-sub">
          {(offer.kind === 'percent' ? 'خصم ' + offer.value + '% على المنتجات' : 'خصم ' + offer.value + ' جنيه على المنتجات')}
          {offer.min_subtotal > 0 ? ' · أقل طلب ' + offer.min_subtotal + ' ج.م' : ''}
        </div>
      )}
      {storeCoupon && storeApplied > 0 && (
        <div className="s3cp-applied"><span>✓ كود {storeCoupon.code} · خصم {storeApplied} ج.م من المنتجات</span><button type="button" onClick={() => onStoreCoupon(null)}>إلغاء</button></div>
      )}
      {coupon && platformApplied > 0 && (
        <div className="s3cp-applied"><span>✓ كود {coupon.code} · خصم {platformApplied} ج.م من المنتجات</span><button type="button" onClick={() => onCoupon(null)}>إلغاء</button></div>
      )}
      {canType && (
        <div className="s3cp-row">
          <input value={code} onChange={(e) => setCode(e.target.value.toUpperCase())} placeholder="اكتب الكود" dir="ltr" aria-label="كود الخصم" />
          <button type="button" className="s3cp-btn" onClick={() => { if (!code.trim()) { setMsg('اكتب الكود الأول'); return; } void apply(); }} disabled={busy}>{busy ? '...' : 'تطبيق'}</button>
        </div>
      )}
      {msg && <div className="s3cp-err">{msg}</div>}
      <div className="s3cp-hint">الخصم على المنتجات بس، والتوصيل زي ما هو.</div>
    </div>
  );
}

type Mine = {
  exists: boolean; code: string; kind: 'percent' | 'amount'; value: number; min_subtotal: number;
  max_uses: number; used_count: number; per_customer: number; expires_at: string | null;
  active: boolean; remaining: number | null; discount_total: number; uses: number;
};

export default function SareeStoreCouponAdmin({ notify, notifyE }: { notify: (s: string, k?: 'ok' | 'err') => void; notifyE?: (s: string) => void }) {
  const [mine, setMine] = useState<Mine | null>(null);
  const [needSql, setNeedSql] = useState(false);
  const [busy, setBusy] = useState(false);
  const [f, setF] = useState({ code: '', kind: 'percent' as 'percent' | 'amount', value: '10', min: '0', maxUses: '0', perCustomer: '1', expires: '' });

  const fail = (m: string) => { if (notifyE) notifyE(m); else notify(m, 'err'); };

  const load = async () => {
    if (!supabase) return;
    const { data, error } = await supabase.rpc('saree_my_store_coupon');
    if (error) { setNeedSql(true); return; }
    setNeedSql(false);
    const r: any = data || {};
    if (!r.ok) { setMine(null); return; }
    if (!r.exists) { setMine({ exists: false, code: '', kind: 'percent', value: 0, min_subtotal: 0, max_uses: 0, used_count: 0, per_customer: 1, expires_at: null, active: false, remaining: null, discount_total: 0, uses: 0 }); return; }
    const m: Mine = {
      exists: true, code: String(r.code || ''), kind: r.kind === 'amount' ? 'amount' : 'percent', value: Number(r.value || 0),
      min_subtotal: Number(r.min_subtotal || 0), max_uses: Number(r.max_uses || 0), used_count: Number(r.used_count || 0),
      per_customer: Number(r.per_customer || 1), expires_at: r.expires_at ? String(r.expires_at) : null, active: Boolean(r.active),
      remaining: r.remaining == null ? null : Number(r.remaining), discount_total: Number(r.discount_total || 0), uses: Number(r.uses || 0)
    };
    setMine(m);
    setF({
      code: m.code, kind: m.kind, value: String(m.value), min: String(m.min_subtotal),
      maxUses: String(m.max_uses), perCustomer: String(m.per_customer),
      expires: m.expires_at ? m.expires_at.slice(0, 10) : ''
    });
  };

  useEffect(() => { void load(); }, []);

  const save = async (active: boolean) => {
    if (!supabase || busy) return;
    const code = f.code.trim().toUpperCase();
    if (!/^[A-Z0-9]{4,16}$/.test(code)) { fail('الكود لازم 4 لـ16 حرف إنجليزي أو رقم'); return; }
    const value = Number(f.value);
    if (!(value > 0)) { fail('اكتب قيمة الخصم'); return; }
    if (f.kind === 'percent' && (value < 1 || value > 50)) { fail('النسبة من 1 لـ50'); return; }
    if (f.kind === 'amount' && value > 500) { fail('المبلغ لحد 500 جنيه'); return; }
    setBusy(true);
    try {
      const { data, error } = await supabase.rpc('saree_store_coupon_save', {
        p_code: code, p_kind: f.kind, p_value: value,
        p_min_subtotal: Number(f.min || 0), p_max_uses: Number(f.maxUses || 0),
        p_per_customer: Number(f.perCustomer || 1),
        p_expires_at: f.expires ? new Date(f.expires + 'T23:59:59').toISOString() : null,
        p_active: active
      });
      if (error) throw error;
      const r: any = data || {};
      if (!r.ok) { fail(String(r.message || 'الكوبون ما اتحفظش')); return; }
      notify(active ? 'تم حفظ الكوبون' : 'تم إيقاف الكوبون');
      await load();
    } catch (e: any) {
      fail(String((e && e.message) || e || 'تعذر حفظ الكوبون'));
    } finally { setBusy(false); }
  };

  if (needSql) {
    return <section className="panel"><h2>كوبون المتجر</h2><p className="muted">الميزة دي محتاجة سكريبت الكوبون يتشغّل في قاعدة البيانات الأول.</p></section>;
  }

  return (
    <section className="panel">
      <h2>كوبون المتجر</h2>
      <p className="muted" style={{ lineHeight: 1.8, marginBottom: 10 }}>
        انت اللي بتعمل كوبونك. الخصم على المنتجات بس والتوصيل زي ما هو، والخصم بيتخصم من إجمالي متجرك.
      </p>

      {mine?.exists && (
        <div className="s3c-box">
          <div className="s3c-head">
            <b>كوبونك الحالي: {mine.code}</b>
            <span className={'s3c-state ' + (mine.active ? 'on' : 'off')}>{mine.active ? 'شغّال' : 'موقوف'}</span>
          </div>
          <div className="s3c-stats">
            <div className="s3c-stat"><b>{mine.uses}</b><span>استخدام</span></div>
            <div className="s3c-stat"><b>{mine.discount_total}</b><span>جنيه خصم</span></div>
            <div className="s3c-stat"><b>{mine.remaining == null ? 'مفتوح' : mine.remaining}</b><span>فاضل</span></div>
          </div>
        </div>
      )}

      <div className="s3c-box">
        <b style={{ color: 'var(--ink)' }}>{mine?.exists ? 'تعديل الكوبون' : 'كوبون جديد'}</b>
        <div className="form-panel s3c-form">
          <label>الكود (4 لـ16 حرف إنجليزي أو رقم)
            <input value={f.code} onChange={(e) => setF({ ...f, code: e.target.value.toUpperCase() })} dir="ltr" placeholder="SAREE10" />
          </label>
          <label>نوع الخصم
            <select value={f.kind} onChange={(e) => setF({ ...f, kind: e.target.value as 'percent' | 'amount' })}>
              <option value="percent">نسبة %</option>
              <option value="amount">مبلغ ثابت جنيه</option>
            </select>
          </label>
          <label>{f.kind === 'percent' ? 'النسبة (1 لـ50)' : 'المبلغ (لحد 500 جنيه)'}
            <input type="number" min="0" value={f.value} onChange={(e) => setF({ ...f, value: e.target.value })} />
          </label>
          <label>أقل قيمة طلب (0 = مفيش حد)
            <input type="number" min="0" value={f.min} onChange={(e) => setF({ ...f, min: e.target.value })} />
          </label>
          <label>أقصى عدد استخدامات (0 = مفتوح)
            <input type="number" min="0" value={f.maxUses} onChange={(e) => setF({ ...f, maxUses: e.target.value })} />
          </label>
          <label>لكل عميل كام مرة
            <input type="number" min="1" value={f.perCustomer} onChange={(e) => setF({ ...f, perCustomer: e.target.value })} />
          </label>
          <label>تاريخ الانتهاء — يوم/شهر/سنة (اختياري)
            <input type="date" className={f.expires ? 's3-date' : 's3-date s3-date-empty'} value={f.expires} onChange={(e) => setF({ ...f, expires: e.target.value })} />
          </label>
        </div>
        <div className="s3c-actions">
          <button type="button" className="primary" disabled={busy} onClick={() => void save(true)}>{busy ? '...' : (mine?.exists ? 'حفظ التعديل' : 'تشغيل الكوبون')}</button>
          {mine?.exists && mine.active && <button type="button" className="outline" disabled={busy} onClick={() => void save(false)}>إيقاف</button>}
        </div>
      </div>

      <p className="muted" style={{ marginTop: 12 }}>
        الكوبون بيتطبق على المنتجات بس، التوصيل زي ما هو، والخصم بيتخصم من إجمالي متجرك انت. لو غيّرت الكود، العدّاد بيبدأ من جديد.
      </p>
    </section>
  );
}
