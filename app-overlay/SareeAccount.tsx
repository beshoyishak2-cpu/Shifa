import { useEffect, useState } from 'react';
import {
  Bell, CalendarDays, ChevronLeft, ClipboardList, Gift, Heart, MapPin,
  Menu, MessageCircle, Moon, Star, Tag, UserRound, Wallet
} from 'lucide-react';
import { supabase } from './lib/supabase';
import './saree-account.css';

// 510: شاشة «حسابي» الجديدة — هيدر بالاسم وتاريخ الانضمام، ٣ كروت (كوبونات/نقاط/محفظة)،
// كارت اللعبة، كارت «هات صاحبك»، وقائمة «عام». الأرقام كلها من السيرفر
// (saree_loyalty_state وsaree_my_credit) وبتتكتب بأرقام لاتينية زي باقي التطبيق.
// كل سطر بيودّي على شاشة موجودة فعلًا — مفيش سطر «قريباً».
// كارت «محفظتي» بيظهر بس لما المحفظة تكون مفتوحة من إعدادات التطبيق.

type Coupon = { code: string; status?: string; expires_at: string };
type Loy = { signed_in: boolean; points: number; spinned_today: boolean; coupons: Coupon[] } | null;

export type SareeAccountProps = {
  signedIn: boolean;
  userId: string | null;
  name: string;
  city: string;
  dark: boolean;
  onToggleDark: () => void;
  onGame: () => void;
  onReferral: () => void;
  onOrders: () => void;
  onFavorites: () => void;
  onAddresses: () => void;
  onProfile: () => void;
  onSupport: () => void;
  onLogin: () => void;
  onMenu: () => void;
  onNotifs: () => void;
  unread: number;
  favoritesCount: number;
  ordersCount: number;
  addressName: string;
};

const NUM = (n: number) => String(Math.max(0, Math.round(Number(n) || 0)));
const money = (n: number) => NUM(n) + ' ج.م';

function joinDate(iso: string) {
  const t = Date.parse(iso);
  if (!Number.isFinite(t)) return '';
  try {
    return new Date(t).toLocaleDateString('ar-EG-u-nu-latn', { day: 'numeric', month: 'long', year: 'numeric' });
  } catch {
    return '';
  }
}

// هوية الحساب المشتركة بين «حسابي» و«ملفي الشخصي»:
// الاسم: profiles.full_name (بيوصل في name) ← الاسم المحفوظ على الجهاز (بياناتي وعناويني) ← «عميل».
// تاريخ الانضمام: profiles.created_at ← تاريخ إنشاء الحساب من الجلسة لو مفيش صف في profiles.
export function useAccountIdentity(o: { signedIn: boolean; userId: string | null; name: string }) {
  const [joined, setJoined] = useState('');
  const [deviceName, setDeviceName] = useState('');

  useEffect(() => {
    try {
      const raw = localStorage.getItem('shifa:customer');
      if (!raw) { setDeviceName(''); return; }
      const v = JSON.parse(raw);
      setDeviceName(String((v && v.name) || '').trim());
    } catch { setDeviceName(''); }
  }, [o.name]);

  useEffect(() => {
    if (!supabase || !o.signedIn) { setJoined(''); return; }
    let alive = true;
    const sb = supabase;
    const fromSession = async () => {
      const { data } = await sb.auth.getUser();
      const c = (data?.user as any)?.created_at;
      if (alive && c) setJoined(String(c));
    };
    if (o.userId) {
      sb.from('profiles').select('created_at').eq('id', o.userId).maybeSingle().then(({ data }: any) => {
        if (!alive) return;
        if (data?.created_at) setJoined(String(data.created_at));
        else void fromSession();
      }, () => { void fromSession(); });
    } else {
      void fromSession();
    }
    return () => { alive = false; };
  }, [o.signedIn, o.userId]);

  const displayName = String(o.name || '').trim() || deviceName || 'عميل';
  return {
    displayName,
    initial: o.signedIn ? (displayName.trim().slice(0, 1) || 'ع') : 'ز',
    when: joined ? joinDate(joined) : ''
  };
}

export default function SareeAccount(props: SareeAccountProps) {
  const { signedIn, userId, name, city, dark, onToggleDark } = props;
  const [loy, setLoy] = useState<Loy>(null);
  const [credit, setCredit] = useState(0);
  const [walletOn, setWalletOn] = useState(false);
  const id = useAccountIdentity({ signedIn, userId, name });

  useEffect(() => {
    if (!supabase) return;
    let alive = true;
    const sb = supabase;
    sb.from('saree_app_config').select('value').eq('key', 'customer_wallet_enabled').maybeSingle().then(({ data }: any) => {
      if (!alive) return;
      setWalletOn(String((data as any)?.value ?? '').toLowerCase().replace(/"/g, '') === 'true');
    }, () => null);
    if (!signedIn) {
      setLoy(null);
      setCredit(0);
      return () => { alive = false; };
    }
    const load = async () => {
      const [l, c] = await Promise.all([
        sb.rpc('saree_loyalty_state'),
        sb.rpc('saree_my_credit')
      ]);
      if (!alive) return;
      if (!l.error && l.data) setLoy(l.data as Loy);
      if (!c.error) setCredit(Number(c.data || 0));
    };
    void load();
    const onLoy = () => void load();
    window.addEventListener('saree3:loyalty', onLoy);
    return () => { alive = false; window.removeEventListener('saree3:loyalty', onLoy); };
  }, [signedIn, userId]);

  const activeCoupons = (loy?.coupons || []).filter(
    (c) => (!c.status || c.status === 'active') && Date.parse(c.expires_at) > Date.now()
  ).length;
  const points = loy?.points || 0;
  const spunToday = !!loy && !!loy.signed_in && !!loy.spinned_today;
  const initial = id.initial;
  const when = id.when;
  const displayName = signedIn ? id.displayName : 'زائر';

  return (
    <div className="s3a" dir="rtl">
      <div className="s3a-head">
        <div className="s3a-head-row">
          <span className="s3a-avatar" aria-hidden="true">{initial}</span>
          <div className="s3a-who">
            <h1>{displayName}</h1>
            {signedIn && when
              ? <p className="s3a-since"><CalendarDays size={12} /> عضو من <b>{when}</b></p>
              : signedIn
                ? <p className="s3a-since">{city || 'سريع'}</p>
                : <p className="s3a-since s3a-since-guest">لسه مسجلش الدخول · {city || 'سريع'}</p>}
          </div>
          <div className="s3a-head-actions">
            <button type="button" className="s3a-hbtn" aria-label="الإشعارات" onClick={props.onNotifs}>
              <Bell size={20} />
              {props.unread > 0 && <i className="s3a-hdot">{props.unread > 9 ? '9+' : props.unread}</i>}
            </button>
            <button type="button" className="s3a-hbtn" aria-label="فتح القائمة" onClick={props.onMenu}><Menu size={22} /></button>
          </div>
        </div>
        {!signedIn && <button type="button" className="s3a-login-full" onClick={props.onLogin}>تسجيل الدخول</button>}
      </div>

      <div className={'s3a-cards' + (walletOn && signedIn ? '' : ' s3a-cards-2')}>
        <button type="button" className="s3a-stat" onClick={props.onGame}>
          <span className="s3a-ico"><Tag size={18} /></span>
          <span className="s3a-val">{NUM(activeCoupons)}</span>
          <span className="s3a-lbl">كوبون متاح</span>
        </button>
        <button type="button" className="s3a-stat" onClick={props.onGame}>
          <span className="s3a-ico"><Star size={18} /></span>
          <span className="s3a-val">{NUM(points)}</span>
          <span className="s3a-lbl">نقاط ولاء</span>
        </button>
        {walletOn && signedIn && (
          <button type="button" className="s3a-stat" onClick={props.onReferral}>
            <span className="s3a-ico"><Wallet size={18} /></span>
            <span className="s3a-val">{money(credit)}</span>
            <span className="s3a-lbl">محفظتي</span>
          </button>
        )}
      </div>

      <button type="button" className="s3a-play" onClick={props.onGame}>
        <span className="s3a-play-txt">
          <span className="s3a-play-h">العب واكسب <i>{NUM(points)} نقاط</i></span>
          <span className="s3a-play-p">{!signedIn ? 'سجّل دخولك عشان تلف العجلة وتكسب كوبونات' : spunToday ? 'لفت النهاردة خلصت · بكرة لفة جديدة' : 'لفتك المجانية مستنية · اكسب كوبونات'}</span>
        </span>
        <span className="s3a-play-btn">لف العجلة<ChevronLeft size={15} /></span>
      </button>

      <button type="button" className="s3a-invite" onClick={props.onReferral}>
        <span className="s3a-invite-ico"><Gift size={20} /></span>
        <span className="s3a-invite-txt">
          <b>هات صاحبك واكسب</b>
          <small>كل صاحب يستلم أول طلب تكسب رصيد</small>
        </span>
        <ChevronLeft size={17} className="s3a-chev" />
      </button>

      <div className="s3a-sec-title"><b>عام</b><small>حسابك وإعداداتك</small></div>

      <div className="s3a-list">
        <button type="button" className="s3a-row" onClick={props.onProfile}>
          <span className="s3a-row-ico"><UserRound size={17} /></span>
          <span className="s3a-row-lab">الملف الشخصي</span>
          <ChevronLeft size={17} className="s3a-chev" />
        </button>
        <button type="button" className="s3a-row" onClick={props.onAddresses}>
          <span className="s3a-row-ico"><MapPin size={17} /></span>
          <span className="s3a-row-lab">عناويني</span>
          <span className="s3a-row-meta">{props.addressName || 'المنزل'}</span>
          <ChevronLeft size={17} className="s3a-chev" />
        </button>
        <button type="button" className="s3a-row" onClick={props.onFavorites}>
          <span className="s3a-row-ico"><Heart size={17} /></span>
          <span className="s3a-row-lab">المفضلة</span>
          <span className="s3a-row-meta">{NUM(props.favoritesCount)} منتج</span>
          <ChevronLeft size={17} className="s3a-chev" />
        </button>
        <button type="button" className="s3a-row" onClick={props.onOrders}>
          <span className="s3a-row-ico"><ClipboardList size={17} /></span>
          <span className="s3a-row-lab">طلباتي</span>
          <span className="s3a-row-meta">{NUM(props.ordersCount)} طلب</span>
          <ChevronLeft size={17} className="s3a-chev" />
        </button>
        <button type="button" className="s3a-row" onClick={props.onSupport}>
          <span className="s3a-row-ico"><MessageCircle size={17} /></span>
          <span className="s3a-row-lab">الدعم والمساعدة</span>
          <ChevronLeft size={17} className="s3a-chev" />
        </button>
        <button type="button" className="s3a-row" onClick={onToggleDark} aria-pressed={dark}>
          <span className="s3a-row-ico"><Moon size={17} /></span>
          <span className="s3a-row-lab">الوضع الليلي</span>
          <span className={'s3a-switch' + (dark ? ' on' : '')} aria-hidden="true" />
        </button>
      </div>
    </div>
  );
}
