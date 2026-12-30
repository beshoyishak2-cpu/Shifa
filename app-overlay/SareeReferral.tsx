import { useEffect, useState } from 'react';
import type { ReactElement } from 'react';
import { supabase } from './lib/supabase';

// الإحالة: كود لكل عميل، ورصيد في المحفظة بعد أول طلب للمدعو.
// كل الأرقام بتيجي من السيرفر (saree_my_referral) — مفيش حساب في المتصفح.
// الألوان من متغيرات التطبيق عشان الوضع الداكن.
// 520: الشكل الجديد (الاتجاه ١ اللي بشوي اختاره) — الكود الأول، وبعده الدعوات
// والرصيد، وبعدهم «عندك كود من صاحبك؟» والشروط. المنطق زي ما هو.

type Info = {
  code: string;
  balance: number;
  invited: number;
  qualified: number;
  pending: number;
  used_code: string | null;
  earned: number;
  spent: number;
};

const ICONS: Record<string, ReactElement> = {
  share: <><path d="M12 15V3" /><path d="m8 7 4-4 4 4" /><path d="M5 13v6a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-6" /></>,
  users: <><path d="M15 19v-1.4a4 4 0 0 0-4-4H6.5a4 4 0 0 0-4 4V19" /><circle cx="8.8" cy="7" r="3.2" /><path d="M21.5 19v-1.4a4 4 0 0 0-3-3.8" /><path d="M15.6 3.6a3.2 3.2 0 0 1 0 6.2" /></>,
  clock: <><circle cx="12" cy="12" r="8.5" /><path d="M12 7.8v4.5l2.7 1.7" /></>,
  check: <><path d="m5 12.5 4.3 4.3L19 7" /></>,
  tag: <><path d="M20.6 12.6 12.6 20.6a2 2 0 0 1-2.8 0l-6.4-6.4A2 2 0 0 1 3 12.8V5a2 2 0 0 1 2-2h7.8a2 2 0 0 1 1.4.6l6.4 6.4a2 2 0 0 1 0 2.6Z" /><circle cx="8" cy="8" r="1.3" /></>,
  spark: <><path d="m12 3.2 2 5.2 5.2 2-5.2 2-2 5.2-2-5.2-5.2-2 5.2-2Z" /></>,
  chev: <><path d="m14 6-6 6 6 6" /></>
};

function Ic({ n, s = 18 }: { n: string; s?: number }) {
  return (
    <svg width={s} height={s} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.9" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">{ICONS[n]}</svg>
  );
}

export function SareeCreditLine() {
  const [credit, setCredit] = useState<number | null>(null);
  useEffect(() => {
    if (!supabase) return;
    let alive = true;
    void supabase.rpc('saree_my_credit').then(({ data, error }) => {
      if (!alive || error) return;
      setCredit(Number(data || 0));
    }, () => null);
    return () => { alive = false; };
  }, []);
  if (credit === null || credit <= 0) return null;
  return (
    <div className="s3r-credit">
      <b>رصيدك من الإحالات: {credit} جنيه</b>
      <small>بيتخصم لوحده من طلباتك، ومش بيتسحب كاش.</small>
    </div>
  );
}

export default function SareeReferral({ notify, notifyE }: { notify: (s: string, k?: 'ok' | 'err') => void; notifyE?: (s: string) => void }) {
  const [info, setInfo] = useState<Info | null>(null);
  const [needLogin, setNeedLogin] = useState(false);
  const [loadErr, setLoadErr] = useState('');
  const [code, setCode] = useState('');
  const [busy, setBusy] = useState(false);
  const [needSql, setNeedSql] = useState(false);
  const [openCode, setOpenCode] = useState(false);
  const [walletOn, setWalletOn] = useState<boolean | null>(null);
  useEffect(() => {
    if (!supabase) return;
    let alive = true;
    void supabase.from('saree_app_config').select('value').eq('key', 'customer_wallet_enabled').maybeSingle().then(({ data }) => {
      if (alive) setWalletOn(String((data as any)?.value ?? '').toLowerCase() === 'true');
    }, () => null);
    return () => { alive = false; };
  }, []);

  const fail = (m: string) => { if (notifyE) notifyE(m); else notify(m, 'err'); };

  const load = async () => {
    if (!supabase) return;
    const { data, error } = await supabase.rpc('saree_my_referral');
    if (error) {
      const msg = String((error as any)?.message || '');
      const code = String((error as any)?.code || '');
      if (code === '42501' || /not_signed_in|permission denied|jwt/i.test(msg)) { setNeedLogin(true); setNeedSql(false); setLoadErr(''); return; }
      if (code === '42883' || /does not exist|schema cache|could not find the function/i.test(msg)) { setNeedSql(true); setNeedLogin(false); setLoadErr(''); return; }
      setLoadErr(msg || 'تعذر تحميل الإحالة'); setNeedSql(false); setNeedLogin(false); return;
    }
    setNeedSql(false); setNeedLogin(false); setLoadErr('');
    const r: any = data || {};
    setInfo({
      code: String(r.code || ''),
      balance: Number(r.balance || 0),
      invited: Number(r.invited || 0),
      qualified: Number(r.qualified || 0),
      pending: Number(r.pending || 0),
      used_code: r.used_code ? String(r.used_code) : null,
      earned: Number(r.earned || 0),
      spent: Number(r.spent || 0)
    });
  };

  useEffect(() => { void load(); }, []);

  const share = () => {
    const text = 'استخدم كود ' + (info?.code || '') + ' في تطبيق سريع. أول طلب يوصلك، انت وأنا ناخد 10 جنيه في المحفظة.';
    try { window.open('https://wa.me/?text=' + encodeURIComponent(text), '_blank'); } catch { /* ignore */ }
  };

  const apply = async () => {
    if (!supabase || busy || code.trim().length < 4) return;
    setBusy(true);
    try {
      const { data, error } = await supabase.rpc('saree_apply_referral_code', { p_code: code.trim() });
      if (error) throw error;
      const r: any = data || {};
      if (r.ok) { notify(String(r.message || 'تم تسجيل الكود')); setCode(''); setOpenCode(false); await load(); }
      else fail(String(r.message || 'الكود مش مقبول'));
    } catch (e: any) {
      fail(String((e && e.message) || e || 'تعذر تسجيل الكود'));
    } finally { setBusy(false); }
  };

  if (needLogin) {
    return <section className="panel" dir="rtl"><h2>هاات صاحبك</h2><p className="muted">سجّل دخولك الأول عشان يبقى ليك كود إحالة خاص بيك، وتقدر تكتب كود صاحبك.</p><p className="muted">الدخول من القائمة الجانبية ← «تسجيل الدخول».</p></section>;
  }
  if (needSql) {
    return <section className="panel"><h2>هاات صاحبك</h2><p className="muted">الميزة دي محتاجة سكريبت الإحالة يتشغّل في قاعدة البيانات الأول.</p></section>;
  }
  if (loadErr) {
    return <section className="panel" dir="rtl"><h2>هاات صاحبك</h2><p className="muted">مش قادرين نحمّل بيانات الإحالة دلوقتي. جرّب تاني بعد شوية.</p><button type="button" className="primary" onClick={() => { setLoadErr(''); void load(); }}>جرّب تاني</button></section>;
  }

  return (
    <div className="s3ref" dir="rtl">
      <h1 className="s3ref-h1">هاات صاحبك</h1>

      <div className="s3ref-card">
        <div className="s3ref-lbl">كودك</div>
        <div className="s3ref-code">{info?.code || '...'}</div>
        <div className="s3ref-hint">صاحبك يكتبه قبل أول طلب</div>
        <button type="button" className="s3ref-cta" onClick={share}><Ic n="share" s={18} /> ابعت الكود على واتساب</button>
      </div>

      <div className="s3ref-tiles">
        <div className="s3ref-tile"><span className="s3ref-ti"><Ic n="users" s={16} /></span><b>{info?.invited ?? 0}</b><small>دعوة</small></div>
        <div className="s3ref-tile"><span className="s3ref-ti"><Ic n="clock" s={16} /></span><b>{info?.pending ?? 0}</b><small>مستني أول طلب</small></div>
        <div className="s3ref-tile"><span className="s3ref-ti"><Ic n="check" s={16} /></span><b>{info?.qualified ?? 0}</b><small>تم</small></div>
      </div>

      <div className="s3ref-row">
        <span className="s3ref-sq"><Ic n="tag" s={19} /></span>
        <div className="s3ref-rt">
          <b>رصيدك {info?.balance ?? 0} ج.م</b>
          <small>كسبت {info?.earned ?? 0} · استخدمت {info?.spent ?? 0} · بيتخصم من طلباتك أوتوماتيك · مش بيتسحب كاش</small>
        </div>
      </div>

      {walletOn === false && (
        <div className="s3ref-note">المحفظة متوقفة حاليًا — المكافأة بتتسجل لك، وبتتفعّل لما المحفظة تتفتح.</div>
      )}

      {!info?.used_code && (
        <>
          <button type="button" className="s3ref-row" onClick={() => setOpenCode(v => !v)} aria-expanded={openCode}>
            <span className="s3ref-sq"><Ic n="spark" s={19} /></span>
            <div className="s3ref-rt"><b>عندك كود من صاحبك؟</b><small>اكتبه قبل أول طلب</small></div>
            <span className="s3ref-chev"><Ic n="chev" s={18} /></span>
          </button>
          {openCode && (
            <div className="s3ref-apply">
              <div className="s3ref-inputrow">
                <input value={code} onChange={(e) => setCode(e.target.value.toUpperCase())} placeholder="اكتب الكود" dir="ltr" aria-label="كود صاحبك" />
                <button type="button" onClick={() => void apply()} disabled={busy}>{busy ? '...' : 'تطبيق'}</button>
              </div>
              <div className="s3ref-note" style={{ padding: '8px 2px 0' }}>مرة واحدة، وقبل أول طلب بس.</div>
            </div>
          )}
        </>
      )}

      <div className="s3ref-conds">
        <b>الشروط</b>
        <div className="s3ref-cond"><i /><span>حساب جديد ورقم موبايل متأكد</span></div>
        <div className="s3ref-cond"><i /><span>كود واحد لكل عميل، ومرة واحدة بس</span></div>
        <div className="s3ref-cond"><i /><span>الطلب الملغي مش بيتحسب</span></div>
        <div className="s3ref-cond"><i /><span>المكافأة بتتحول بعد أول طلب يوصله</span></div>
        <div className="s3ref-cond"><i /><span>الرصيد بيتخصم من الطلبات بس</span></div>
      </div>
    </div>
  );
}
