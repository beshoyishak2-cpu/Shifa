import { useEffect, useState } from 'react';
import { Bell, CalendarDays, Moon, Trash2, Wallet } from 'lucide-react';
import { supabase } from './lib/supabase';
import { checkPushPermission, isNativeApp, registerDevicePush } from './lib/mobile';
import { notifPrefOn, setNotifPref } from './sareeNotifPref';
import { useAccountIdentity } from './SareeAccount';
import './saree-account.css';

// 511: شاشة «ملفي الشخصي» — هيدر بالاسم وتاريخ الانضمام وزرار «تعديل»، ٣ كروت
// (المحفظة / النقاط / إجمالي الطلبات)، «الإعدادات» (الوضع الليلي + الإشعارات)،
// «إدارة الحساب» (طلب حذف الحساب)، وسطر الإصدار.
// الأرقام من السيرفر: النقاط من saree_loyalty_state، المحفظة من saree_my_credit
// (وبتظهر بس لو customer_wallet_enabled مفتوح)، وإجمالي الطلبات عدّ حقيقي من orders + errand_requests.
// الإشعارات: السويتش بيقرا ويكتب profiles.notifications_enabled، وبيظهر مفتوح بس لو
// التفضيل مفتوح وإذن الجهاز ممنوح. حذف الحساب بيسجّل طلب في saree_account_deletion_requests
// والإدارة بتراجعه — مفيش حذف فوري.

type Props = {
  signedIn: boolean;
  userId: string | null;
  name: string;
  city: string;
  dark: boolean;
  build: string;
  onToggleDark: () => void;
  onEdit: () => void;
  notify: (s: string, k?: 'ok' | 'err') => void;
};

const NUM = (n: number) => String(Math.max(0, Math.round(Number(n) || 0)));
const money = (n: number) => NUM(n) + ' ج.م';

export default function SareeProfileScreen(props: Props) {
  const { signedIn, userId, name, city, dark, onToggleDark, notify } = props;
  const id = useAccountIdentity({ signedIn, userId, name });

  const [walletOn, setWalletOn] = useState(false);
  const [credit, setCredit] = useState(0);
  const [points, setPoints] = useState(0);
  const [totalOrders, setTotalOrders] = useState<number | null>(null);

  const [prefOn, setPrefOn] = useState(notifPrefOn());
  const [permOn, setPermOn] = useState(false);
  const [notifBusy, setNotifBusy] = useState(false);

  const [delOpen, setDelOpen] = useState(false);
  const [delReason, setDelReason] = useState('');
  const [delBusy, setDelBusy] = useState(false);
  const [delDone, setDelDone] = useState(false);
  const [delPending, setDelPending] = useState(false);

  const refreshPerm = async () => {
    if (isNativeApp()) {
      const s = await checkPushPermission().catch(() => 'unknown');
      setPermOn(s === 'granted');
      return;
    }
    setPermOn(typeof Notification !== 'undefined' && Notification.permission === 'granted');
  };

  useEffect(() => {
    void refreshPerm();
    if (!supabase) return;
    let alive = true;
    const sb = supabase;
    sb.from('saree_app_config').select('value').eq('key', 'customer_wallet_enabled').maybeSingle().then(({ data }: any) => {
      if (!alive) return;
      setWalletOn(String((data as any)?.value ?? '').toLowerCase().replace(/"/g, '') === 'true');
    }, () => null);
    if (!signedIn) return () => { alive = false; };
    void sb.rpc('saree_loyalty_state').then(({ data, error }: any) => {
      if (alive && !error && data) setPoints(Number(data.points) || 0);
    }, () => null);
    void sb.rpc('saree_my_credit').then(({ data, error }: any) => {
      if (alive && !error) setCredit(Number(data) || 0);
    }, () => null);
    if (userId) {
      sb.from('profiles').select('notifications_enabled').eq('id', userId).maybeSingle().then(({ data }: any) => {
        if (!alive) return;
        const on = data?.notifications_enabled !== false;
        setPrefOn(on);
        setNotifPref(on);
      }, () => null);
      sb.from('saree_account_deletion_requests').select('id,status').eq('user_id', userId).eq('status', 'pending').maybeSingle().then(({ data }: any) => {
        if (alive && data?.id) setDelPending(true);
      }, () => null);
    }
    return () => { alive = false; };
  }, [signedIn, userId]);

  useEffect(() => {
    if (!supabase || !signedIn || !userId) { setTotalOrders(null); return; }
    let alive = true;
    const sb = supabase;
    (async () => {
      const [o, e] = await Promise.all([
        sb.from('orders').select('id', { count: 'exact', head: true }).eq('customer_id', userId),
        sb.from('errand_requests').select('id', { count: 'exact', head: true }).eq('customer_id', userId)
      ]);
      if (!alive) return;
      if (o.error && e.error) { setTotalOrders(null); return; }
      setTotalOrders((typeof (o as any).count === 'number' ? (o as any).count : 0) + (typeof (e as any).count === 'number' ? (e as any).count : 0));
    })().catch(() => null);
    return () => { alive = false; };
  }, [signedIn, userId]);

  const notifOn = prefOn && permOn;

  const toggleNotif = async () => {
    if (notifBusy) return;
    setNotifBusy(true);
    const next = !prefOn;
    setPrefOn(next);
    setNotifPref(next);
    if (supabase && userId) {
      void supabase.from('profiles').update({ notifications_enabled: next }).eq('id', userId).then(() => null, () => null);
    }
    if (next) {
      try {
        if (isNativeApp()) {
          await registerDevicePush((tok) => {
            void supabase?.rpc('saree_register_device', { p_token: tok, p_platform: 'android' }).then(() => null, () => null);
          });
        } else if (typeof Notification !== 'undefined' && Notification.permission !== 'granted') {
          await Notification.requestPermission();
        }
      } catch { /* الإذن لسه مقفول */ }
      await refreshPerm();
      const granted = isNativeApp()
        ? (await checkPushPermission().catch(() => 'denied')) === 'granted'
        : (typeof Notification !== 'undefined' && Notification.permission === 'granted');
      if (!granted) notify('الإشعارات اتفعّلت جوه التطبيق — بس إذن الجهاز لسه مقفول، افتحه من إعدادات التطبيق');
    } else {
      notify('الإشعارات اتقفلت', 'ok');
    }
    setNotifBusy(false);
  };

  const sendDelete = async () => {
    if (delBusy || !supabase || !userId) return;
    setDelBusy(true);
    const { error } = await supabase.from('saree_account_deletion_requests').insert({
      user_id: userId,
      phone: null,
      full_name: id.displayName || null,
      reason: delReason.trim() || null
    });
    setDelBusy(false);
    if (error) {
      if (/duplicate|unique/i.test(String(error.message || ''))) { setDelPending(true); setDelOpen(false); return; }
      notify('مقدرناش نسجّل الطلب — جرّب تاني', 'err');
      return;
    }
    setDelDone(true);
    setDelPending(true);
    setDelOpen(false);
  };

  const showWallet = walletOn && signedIn;

  return (
    <div className="s3a s3a-myprofile" dir="rtl">
      <div className="s3a-head">
        <div className="s3a-head-row">
          <span className="s3a-avatar" aria-hidden="true">{id.initial}</span>
          <div className="s3a-who">
            <h1>{signedIn ? id.displayName : 'زائر'}</h1>
            {signedIn && id.when
              ? <p className="s3a-since"><CalendarDays size={12} /> عضو من <b>{id.when}</b></p>
              : <p className="s3a-since">{signedIn ? (city || 'سريع') : 'لسه مسجلش الدخول'}</p>}
          </div>
          {signedIn && <button type="button" className="s3a-edit" onClick={props.onEdit}>تعديل</button>}
        </div>
      </div>

      <div className={'s3a-cards' + (showWallet ? '' : ' s3a-cards-2')}>
        {showWallet && (
          <div className="s3a-stat">
            <span className="s3a-ico"><Wallet size={18} /></span>
            <span className="s3a-val">{money(credit)}</span>
            <span className="s3a-lbl">محفظتي</span>
          </div>
        )}
        <div className="s3a-stat">
          <span className="s3a-ico">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M12 3.4l2.7 5.5 6 .9-4.3 4.2 1 6-5.4-2.8-5.4 2.8 1-6L3.3 9.8l6-.9z" /></svg>
          </span>
          <span className="s3a-val">{NUM(points)}</span>
          <span className="s3a-lbl">نقاطي</span>
        </div>
        <div className="s3a-stat">
          <span className="s3a-ico">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><rect x="4" y="3" width="16" height="18" rx="3" /><path d="M8 8h8M8 12h8M8 16h5" /></svg>
          </span>
          <span className="s3a-val">{totalOrders == null ? '—' : NUM(totalOrders)}</span>
          <span className="s3a-lbl">إجمالي الطلبات</span>
        </div>
      </div>

      <div className="s3a-sec-title"><b>الإعدادات</b><small>تفضيلاتك</small></div>
      <div className="s3a-list">
        <button type="button" className="s3a-row" onClick={onToggleDark} aria-pressed={dark}>
          <span className="s3a-row-ico"><Moon size={17} /></span>
          <span className="s3a-row-lab">الوضع الليلي</span>
          <span className={'s3a-switch' + (dark ? ' on' : '')} aria-hidden="true" />
        </button>
        <button type="button" className="s3a-row" onClick={() => void toggleNotif()} aria-pressed={notifOn} disabled={notifBusy}>
          <span className="s3a-row-ico"><Bell size={17} /></span>
          <span className="s3a-row-lab">الإشعارات</span>
          <span className={'s3a-switch' + (notifOn ? ' on' : '')} aria-hidden="true" />
        </button>
      </div>

      <div className="s3a-sec-title"><b>إدارة الحساب</b></div>
      <div className="s3a-list">
        <button type="button" className="s3a-row s3a-danger" onClick={() => { if (delPending) { notify('فيه طلب حذف مسجّل بالفعل — بنراجعه'); return; } setDelOpen(true); }}>
          <span className="s3a-row-ico"><Trash2 size={17} /></span>
          <span className="s3a-row-lab">حذف الحساب</span>
          <span className="s3a-row-meta">{delPending ? 'طلب قيد المراجعة' : ''}</span>
          <svg className="s3a-chev" width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M14 6l-6 6 6 6" /></svg>
        </button>
      </div>

      <div className="s3a-ver">سريع · الإصدار 1.0 · بناء {props.build}</div>

      {delOpen && (
        <div className="overlay s3a-overlay" onClick={() => setDelOpen(false)}>
          <div className="dialog s3a-sheet" onClick={(e) => e.stopPropagation()}>
            <h2>حذف الحساب</h2>
            <p className="s3a-sheet-p">
              هنبعت طلب حذف لفريق سريع. حسابك <b>مش هيتقفل على طول</b> — بنراجع الطلب الأول وبنكلمك على رقمك قبل أي حاجة.
            </p>
            <label className="s3a-sheet-lab">
              لو حابب تقولنا السبب (اختياري)
              <textarea value={delReason} onChange={(e) => setDelReason(e.target.value)} placeholder="اكتب سببك هنا…" maxLength={300} />
            </label>
            <div className="s3a-sheet-actions">
              <button type="button" className="s3a-sheet-cancel" onClick={() => setDelOpen(false)}>رجوع</button>
              <button type="button" className="s3a-sheet-ok" disabled={delBusy} onClick={() => void sendDelete()}>{delBusy ? 'بنسجّل الطلب…' : 'تأكيد طلب الحذف'}</button>
            </div>
          </div>
        </div>
      )}

      {delDone && (
        <div className="overlay s3a-overlay" onClick={() => setDelDone(false)}>
          <div className="dialog s3a-sheet" onClick={(e) => e.stopPropagation()}>
            <h2>طلبك اتسجل</h2>
            <p className="s3a-sheet-p">فريق سريع هيراجع طلب حذف الحساب وهيكلمك على رقمك قبل أي إجراء. حسابك شغال عادي لحد ما نتواصل معاك.</p>
            <div className="s3a-sheet-actions">
              <button type="button" className="s3a-sheet-ok orange" onClick={() => setDelDone(false)}>تمام</button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
