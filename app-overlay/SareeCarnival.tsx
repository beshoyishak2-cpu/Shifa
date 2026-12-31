import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { createPortal } from 'react-dom';
import { supabase } from './lib/supabase';
import { useSareeDark } from './sareeTheme';
import './saree-carnival.css';

// 480: لعبة الولاء «كرنفال سريع» — كرت الرئيسية + شاشة العجلة + مسار النقاط + شيت الكوبون.
// كل الأرقام والحسابات من السيرفر (saree_loyalty_*). الأرقام لاتينية زي باقي التطبيق،
// والألوان من متغيرات اللعبة في saree-carnival.css (الوضع الغامق هو الأصل والفاتح مرايته).

export type LoyaltyCoupon = {
  code: string;
  kind: 'amount' | 'percent';
  value: number;
  min_order: number;
  expires_at: string;
  source: 'points' | 'wheel';
  status?: string;
};

export type LoyaltyState = {
  ok: boolean;
  signed_in: boolean;
  points: number;
  spinned_today: boolean;
  week_used: boolean;
  week_free_at: string | null;
  coupon: LoyaltyCoupon | null;
  coupons: LoyaltyCoupon[];
};

// نفس ترتيب قطاعات العجلة في saree_loyalty_spin() — أي تغيير هنا لازم يتغيّر هناك كمان.
export const CARNIVAL_SEGMENTS = [
  { label: '10 نقاط', tone: 'orange' },
  { label: '30 ج.م', tone: 'gold' },
  { label: 'خصم 10%', tone: 'orange' },
  { label: '10 ج.م', tone: 'navy' },
  { label: '5 نقاط', tone: 'orange' },
  { label: '25 ج.م', tone: 'navy' },
  { label: '20 ج.م', tone: 'orange' },
  { label: '10 نقاط', tone: 'navy' }
];

const MILESTONES = [10, 100, 250];
const WEEK_LETTERS = ['س', 'ح', 'ن', 'ث', 'ر', 'خ', 'ج']; // السبت .. الجمعة

const money = (n: number) => String(Math.round(Number(n) || 0));
const num = (n: number) => String(Math.max(0, Math.round(Number(n) || 0)));

function daysLeft(iso: string | null | undefined) {
  if (!iso) return 0;
  const ms = Date.parse(iso) - Date.now();
  if (!Number.isFinite(ms) || ms <= 0) return 0;
  return Math.ceil(ms / 86400000);
}

function weekStrip(now = new Date()) {
  const idx = (now.getDay() + 1) % 7; // 0 = السبت
  return WEEK_LETTERS.map((letter, i) => ({
    letter,
    state: i < idx ? 'done' : i === idx ? 'today' : 'next'
  }));
}

function useLoyalty() {
  const [state, setState] = useState<LoyaltyState | null>(null);
  const [failed, setFailed] = useState(false);
  const load = useCallback(async () => {
    if (!supabase) {
      setFailed(true);
      return;
    }
    try {
      const { data, error } = await supabase.rpc('saree_loyalty_state');
      if (error) {
        setFailed(true);
        return;
      }
      setFailed(false);
      setState(data as LoyaltyState);
    } catch {
      setFailed(true);
    }
  }, []);
  useEffect(() => {
    void load();
    const onRefresh = () => void load();
    window.addEventListener('saree3:loyalty', onRefresh);
    return () => window.removeEventListener('saree3:loyalty', onRefresh);
  }, [load]);
  return { state, failed, load };
}

const pingLoyalty = () => {
  try {
    window.dispatchEvent(new Event('saree3:loyalty'));
  } catch {
    /* المتصفح مش مدعوم */
  }
};

function DayStrip({ compact }: { compact?: boolean }) {
  const days = useMemo(() => weekStrip(), []);
  return (
    <div className={'s3c-days' + (compact ? ' s3c-days-sm' : '')} aria-hidden="true">
      {days.map((d, i) => (
        <span key={i} className={'s3c-day s3c-day-' + d.state}>
          <b>{d.letter}</b>
          <i>{d.state === 'done' ? '✓' : d.state === 'today' ? 'اليوم' : '·'}</i>
        </span>
      ))}
    </div>
  );
}

function MiniWheel() {
  return (
    <span className="s3c-mini-wheel" aria-hidden="true">
      <span className="s3c-mini-hub" />
    </span>
  );
}

// ───────────────────────────── كرت الرئيسية ─────────────────────────────
export function SareeCarnivalCard({ onOpen }: { onOpen: () => void }) {
  const { state } = useLoyalty();
  const points = state?.points ?? 0;
  const canSpin = !!state?.signed_in && !state.spinned_today;
  return (
    <div
      className="s3c-card s3c-card-xxs"
      role="button"
      tabIndex={0}
      aria-label="كرنفال سريع — لفة مجانية كل يوم"
      onClick={onOpen}
      onKeyDown={(e) => {
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault();
          onOpen();
        }
      }}
    >
      <span className="s3c-rays" aria-hidden="true" />
      <div className="s3c-card-head">
        <MiniWheel />
        <div className="s3c-card-titles">
          <b>كرنفال سريع</b>
          <small>لفة مجانية كل يوم · واجمع نقاط</small>
        </div>
        <span className="s3c-chip s3c-chip-points">
          {num(points)} <em>نقطة</em>
        </span>
      </div>
      <DayStrip compact />
      <div className="s3c-card-cta">
        <i>مجاناً</i>
        <span>{canSpin ? 'لف العجلة دلوقتي' : 'شوف نقاطك'}</span>
      </div>
    </div>
  );
}

// ───────────────────────────── شيت الكوبون ─────────────────────────────
export function SareeCouponSheet({
  coupon,
  onClose,
  onOrder
}: {
  coupon: LoyaltyCoupon;
  onClose: () => void;
  onOrder: () => void;
}) {
  const isPercent = coupon.kind === 'percent';
  return (
    <div className="s3c-sheet-wrap" role="dialog" aria-modal="true" aria-label="كوبونك جاهز">
      <div className="s3c-sheet-back" onClick={onClose} />
      <div className="s3c-sheet">
        <div className="s3c-sheet-top">
          <span className="s3c-rays" aria-hidden="true" />
          <small>مبروك يا بطل!</small>
          <b className="s3c-sheet-value">{isPercent ? money(coupon.value) + '%' : money(coupon.value)}</b>
          <span className="s3c-sheet-sub">{isPercent ? 'خصم على طلبك الجاي' : 'ج.م خصم على طلبك الجاي'}</span>
          <i className="s3c-sheet-notch s3c-sheet-notch-r" aria-hidden="true" />
          <i className="s3c-sheet-notch s3c-sheet-notch-l" aria-hidden="true" />
        </div>
        <div className="s3c-sheet-body">
          <b className="s3c-sheet-title">كوبونك جاهز</b>
          <p className="s3c-sheet-note">يتطبق تلقائياً على أول طلب من {money(coupon.min_order)} ج.م</p>
          <div className="s3c-code">
            <b dir="ltr">{coupon.code}</b>
            <small>صالح {daysLeft(coupon.expires_at)} أيام من الإصدار</small>
          </div>
          <button type="button" className="s3c-btn s3c-btn-main" onClick={onOrder}>
            يلا نطلب بيه
          </button>
          <button type="button" className="s3c-btn s3c-btn-ghost" onClick={onClose}>
            هستخدمه بعدين
          </button>
        </div>
      </div>
    </div>
  );
}

// ───────────────────────────── العجلة ─────────────────────────────
const S3C_STAR = (() => {
  const p: string[] = [];
  for (let i = 0; i < 10; i++) {
    const a = ((-90 + i * 36) * Math.PI) / 180;
    const r = i % 2 ? 2.75 : 6.6;
    p.push(`${(r * Math.cos(a)).toFixed(2)},${(r * Math.sin(a)).toFixed(2)}`);
  }
  return p.join(' ');
})();

function Wheel({ rotation, spinning, phase, hit }: { rotation: number; spinning: boolean; phase: 'idle' | 'creep' | 'spin'; hit: boolean }) {
  const R = 104;
  const C = 120;
  const SEG = 45;
  const rad = (a: number) => (a * Math.PI) / 180;
  const slice = (i: number) => {
    const a0 = -90 - SEG / 2 + i * SEG;
    const a1 = a0 + SEG;
    const x1 = C + R * Math.cos(rad(a0));
    const y1 = C + R * Math.sin(rad(a0));
    const x2 = C + R * Math.cos(rad(a1));
    const y2 = C + R * Math.sin(rad(a1));
    return `M ${C} ${C} L ${x1.toFixed(2)} ${y1.toFixed(2)} A ${R} ${R} 0 0 1 ${x2.toFixed(2)} ${y2.toFixed(2)} Z`;
  };
  const fillOf: Record<string, string> = { orange: 'url(#s3cOrange)', navy: 'url(#s3cNavy)', gold: 'url(#s3cAmber)' };
  const iconOf = (label: string) => (label.includes('نقاط') ? 'star' : label.includes('%') ? 'pct' : 'coin');
  const studs = Array.from({ length: 28 }, (_, i) => {
    const a = rad(i * (360 / 28) - 90);
    return { x: C + 110.6 * Math.cos(a), y: C + 110.6 * Math.sin(a), b: i % 2 === 1 };
  });
  const transition =
    phase === 'creep' ? 'transform 2.4s linear' : phase === 'spin' ? 'transform 4s cubic-bezier(.12,.74,.1,1)' : 'none';
  return (
    <div className={'s3c-wheel' + (spinning ? ' is-spinning' : '') + (hit ? ' is-hit' : '')}>
      <svg viewBox="0 0 240 240" className="s3c-wheel-svg" role="img" aria-label="عجلة كرنفال سريع">
        <defs>
          <linearGradient id="s3cRing" x1="0.1" y1="0" x2="0.75" y2="1">
            <stop offset="0" stopColor="#FFFCEB" /><stop offset="0.14" stopColor="#FFE7A8" />
            <stop offset="0.34" stopColor="#F9C558" /><stop offset="0.52" stopColor="#E2A232" />
            <stop offset="0.68" stopColor="#F7C662" /><stop offset="0.85" stopColor="#D2912A" />
            <stop offset="1" stopColor="#FFEFC4" />
          </linearGradient>
          <radialGradient id="s3cNavy" cx="0.42" cy="0.34" r="0.72">
            <stop offset="0" stopColor="#31465F" /><stop offset="0.55" stopColor="#16202E" /><stop offset="1" stopColor="#080D15" />
          </radialGradient>
          <radialGradient id="s3cOrange" cx="0.42" cy="0.34" r="0.72">
            <stop offset="0" stopColor="#FF8F55" /><stop offset="0.5" stopColor="#FF5A1F" /><stop offset="1" stopColor="#C93A05" />
          </radialGradient>
          <radialGradient id="s3cAmber" cx="0.42" cy="0.34" r="0.72">
            <stop offset="0" stopColor="#FFE9AE" /><stop offset="0.45" stopColor="#F9C258" /><stop offset="1" stopColor="#C8891F" />
          </radialGradient>
          <radialGradient id="s3cHub" cx="0.34" cy="0.26" r="0.9">
            <stop offset="0" stopColor="#FFFBE8" /><stop offset="0.3" stopColor="#FFE0A0" />
            <stop offset="0.62" stopColor="#F2B84C" /><stop offset="0.86" stopColor="#C9882A" /><stop offset="1" stopColor="#F6C877" />
          </radialGradient>
          <linearGradient id="s3cGoldIco" x1="0.1" y1="0" x2="0.45" y2="1">
            <stop offset="0" stopColor="#FFFDF0" /><stop offset="0.4" stopColor="#FFDC8C" /><stop offset="1" stopColor="#C8811C" />
          </linearGradient>
          <linearGradient id="s3cPtr" x1="0.2" y1="0" x2="0.6" y2="1">
            <stop offset="0" stopColor="#FFF6DC" /><stop offset="0.45" stopColor="#FFD98A" /><stop offset="1" stopColor="#C8811C" />
          </linearGradient>
          <radialGradient id="s3cBulb" cx="0.5" cy="0.5" r="0.5">
            <stop offset="0" stopColor="#FFFDF4" stopOpacity="0.95" /><stop offset="0.35" stopColor="#FFE9B4" stopOpacity="0.55" />
            <stop offset="0.7" stopColor="#FFC65A" stopOpacity="0.22" /><stop offset="1" stopColor="#FFC65A" stopOpacity="0" />
          </radialGradient>
          <radialGradient id="s3cGloss" cx="0.34" cy="0.2" r="0.62">
            <stop offset="0" stopColor="#FFFFFF" stopOpacity="0.11" /><stop offset="0.5" stopColor="#FFFFFF" stopOpacity="0.035" />
            <stop offset="1" stopColor="#FFFFFF" stopOpacity="0" />
          </radialGradient>
        </defs>

        <circle cx={C} cy={C} r={112.6} fill="none" stroke="url(#s3cRing)" strokeWidth={14.2} />
        <circle cx={C} cy={C} r={119.2} fill="none" stroke="#FFEFC4" strokeOpacity={0.45} strokeWidth={0.9} />
        <circle cx={C} cy={C} r={105.4} fill="none" stroke="#8A5A16" strokeOpacity={0.5} strokeWidth={1.1} />

        {studs.map((s, i) => (
          <g key={'b' + i} className={s.b ? 's3c-stud-b' : 's3c-stud-a'}>
            <circle cx={s.x} cy={s.y} r={6.4} fill="url(#s3cBulb)" />
            <circle cx={s.x} cy={s.y} r={1.75} fill="#FFF7DC" />
            <circle cx={s.x} cy={s.y} r={1.75} fill="none" stroke="#FFD37A" strokeOpacity={0.7} strokeWidth={0.6} />
          </g>
        ))}

        <g style={{ transform: `rotate(${rotation}deg)`, transformOrigin: `${C}px ${C}px`, transition }}>
          {CARNIVAL_SEGMENTS.map((s, i) => (
            <path key={i} d={slice(i)} fill={fillOf[s.tone] || fillOf.orange} stroke="#0B0F16" strokeOpacity={0.85} strokeWidth={1.3} />
          ))}
          {CARNIVAL_SEGMENTS.map((s, i) => (
            <path key={'e' + i} d={slice(i)} fill="none" stroke="#FFDFA2" strokeOpacity={0.6} strokeWidth={0.55} />
          ))}
          {CARNIVAL_SEGMENTS.map((s, i) => {
            const deg = -90 + i * SEG;
            const ix = C + 84 * Math.cos(rad(deg));
            const iy = C + 84 * Math.sin(rad(deg));
            const kind = iconOf(s.label);
            return (
              <g key={'i' + i} transform={`translate(${ix.toFixed(2)} ${iy.toFixed(2)}) rotate(${deg + 90})`}>
                {kind === 'star' ? (
                  <polygon points={S3C_STAR} fill="url(#s3cGoldIco)" stroke="#8A5A16" strokeWidth={0.5} strokeOpacity={0.55} />
                ) : kind === 'pct' ? (
                  <>
                    <circle r={5.6} fill="url(#s3cGoldIco)" stroke="#8A5A16" strokeWidth={0.5} strokeOpacity={0.55} />
                    <text y={2.3} textAnchor="middle" fontSize={7.2} fontWeight={900} fill="#7A4E12">%</text>
                  </>
                ) : (
                  <>
                    <circle r={6.5} fill="url(#s3cGoldIco)" stroke="#8A5A16" strokeWidth={0.55} strokeOpacity={0.6} />
                    <circle r={4.6} fill="none" stroke="#FFF6DC" strokeWidth={0.8} strokeOpacity={0.85} />
                    <path d="M0 -2.6 L1.6 0 L0 2.6 L-1.6 0 Z" fill="#C8871F" opacity={0.85} />
                  </>
                )}
              </g>
            );
          })}
          {CARNIVAL_SEGMENTS.map((s, i) => {
            const deg = -90 + i * SEG;
            const tx = C + 61 * Math.cos(rad(deg));
            const ty = C + 61 * Math.sin(rad(deg));
            return (
              <text
                key={'t' + i}
                x={tx.toFixed(2)}
                y={ty.toFixed(2)}
                className={'s3c-seg-label' + (s.tone === 'gold' ? ' on-gold' : '')}
                textAnchor="middle"
                dominantBaseline="middle"
                transform={`rotate(${deg + 90} ${tx.toFixed(2)} ${ty.toFixed(2)})`}
              >
                {s.label}
              </text>
            );
          })}
        </g>

        <circle cx={C} cy={C} r={43} fill="#2A1B08" opacity={0.28} />
        <circle cx={C} cy={C} r={41.5} fill="url(#s3cHub)" stroke="#B87A22" strokeWidth={1.2} />
        <circle cx={C} cy={C} r={36} fill="none" stroke="#FFF3D0" strokeOpacity={0.6} strokeWidth={0.8} />
        <circle cx={C} cy={C} r={112} fill="url(#s3cGloss)" pointerEvents="none" />

        <g className="s3c-ptr">
          <path d="M120 46 C110 33 104 25.5 104 16 C104 7.2 111.2 1.5 120 1.5 C128.8 1.5 136 7.2 136 16 C136 25.5 130 33 120 46 Z" fill="#FFC65A" opacity={0.3} />
          <path d="M120 41 C112 30.5 106.5 24 106.5 15.8 C106.5 8.4 112.5 4 120 4 C127.5 4 133.5 8.4 133.5 15.8 C133.5 24 128 30.5 120 41 Z" fill="url(#s3cPtr)" stroke="#9A6413" strokeWidth={0.8} />
          <circle cx={120} cy={15.6} r={7.7} fill="#FF5A1F" stroke="#B03A0B" strokeWidth={0.7} />
          <circle cx={117.6} cy={13.1} r={2.5} fill="#FFD9C2" opacity={0.45} />
        </g>
      </svg>
      <img className="s3c-hub-logo" src="/brand/saree-trip-bike.svg" alt="" aria-hidden="true" />
    </div>
  );
}

// ───────────────────────────── مسار النقاط ─────────────────────────────
function PointsPath({ points }: { points: number }) {
  // مسار واحد واضح: الهدية آخر الخط، المحطات متساوية، وكل كلام متوسّط تحت محطته
  const stops = MILESTONES;
  const last = stops[stops.length - 1];
  const curPos = 10 + (Math.min(points, last) / last) * 80; // نسبة من اليمين
  const next = stops.find((v) => points < v);
  const fill = Math.max(0, Math.min(100, ((curPos - 10) / 80) * 100));
  return (
    <div className="s3c-path">
      <span className="s3c-rail" aria-hidden="true">
        <i style={{ width: fill + '%' }} />
      </span>
      <div className="s3c-lane">
        <span className="s3c-cell" aria-hidden="true" />
        {stops.map((v) => (
            <span
              key={v}
              className={'s3c-cell s3c-stop' + (points >= v ? ' is-done' : '') + (v === next ? ' is-next' : '')}
            >
              <i className="s3c-dot" aria-hidden="true" />
              <small className="s3c-lbl">{num(v)} نقطة</small>
              {v === next && <em className="s3c-lbl s3c-lbl-next">الجاية</em>}
            </span>
          ))}
        <span className="s3c-cell s3c-gift-end">
          <span className="s3c-gift-ic" aria-hidden="true">
            <svg viewBox="0 0 24 24" width="24" height="24">
              <path d="M3 11h18v9H3z" fill="currentColor" opacity=".9" />
              <path d="M2 7h20v4H2z" fill="currentColor" />
              <path d="M11 7v13M13 7v13" stroke="#fff" strokeWidth="1.6" />
              <path d="M12 7c-2.4 0-4-1-4-2.4C8 3.3 9 2.6 10 2.6c1.6 0 2 2 2 4.4zm0 0c2.4 0 4-1 4-2.4 0-1.3-1-2-2-2-1.6 0-2 2-2 4.4z" fill="currentColor" />
            </svg>
          </span>
          <small className="s3c-lbl s3c-lbl-gift">هدية</small>
        </span>
      </div>
      <span className="s3c-you" style={{ right: curPos + '%' }}>
        <small>أنت هنا</small>
        <i aria-hidden="true" />
        <b>{num(points)}</b>
      </span>
    </div>
  );
}

// ───────────────────────────── الشاشة ─────────────────────────────
function Confetti() {
  return (
    <div className="s3c-confetti" aria-hidden="true">
      {Array.from({ length: 18 }).map((_, i) => (
        <i key={i} />
      ))}
    </div>
  );
}

export function SareeCarnivalScreen({
  onClose,
  onOrder,
  notify
}: {
  onClose: () => void;
  onOrder: () => void;
  notify: (s: string, k?: 'ok' | 'err') => void;
}) {
  const { state, failed, load } = useLoyalty();
  // اللعبة بألوان الموك-أب في الوضعين: مفيش نسخة بيضا تانية
  const dark = useSareeDark();
  const [view, setView] = useState<'wheel' | 'points'>('wheel');
  const [rotation, setRotation] = useState(0);
  const [spinning, setSpinning] = useState(false);
  const [sheet, setSheet] = useState<LoyaltyCoupon | null>(null);
  const [busy, setBusy] = useState(false);
  const [phase, setPhase] = useState<'idle' | 'creep' | 'spin'>('idle');
  const [hit, setHit] = useState(false);
  const rotRef = useRef(0);

  const points = state?.points ?? 0;
  const spinned = !!state?.spinned_today;
  const weekUsed = !!state?.week_used;
  const weekFreeIn = daysLeft(state?.week_free_at);
  const nextThreshold = points < 100 ? 100 : 250;
  const toNext = Math.max(0, nextThreshold - points);
  const canRedeem = !!state?.signed_in && points >= 100 && !weekUsed;

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onClose();
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [onClose]);

  // اللعبة شاشة كاملة: بنخفي شريط التنقل السفلي بتاع التطبيق ونقفل سكرول الصفحة تحتها
  useEffect(() => {
    document.body.classList.add('s3c-open');
    return () => document.body.classList.remove('s3c-open');
  }, []);

  // زرار الرجوع في الموبايل: يقفل الشيت الأول، وبعدين يرجع من مسار النقاط للعجلة، وبعدين يقفل اللعبة
  useEffect(() => {
    const onBack = (e: Event) => {
      const det = (e as CustomEvent).detail as { handled?: boolean } | undefined;
      if (!det) return;
      det.handled = true;
      if (sheet) setSheet(null);
      else if (view === 'points') setView('wheel');
      else onClose();
    };
    window.addEventListener('saree3:back', onBack as EventListener);
    return () => window.removeEventListener('saree3:back', onBack as EventListener);
  }, [sheet, view, onClose]);

  const spin = async () => {
    if (spinning || busy) return;
    if (!supabase) {
      notify('اللعبة محتاجة اتصال بالإنترنت', 'err');
      return;
    }
    if (!state?.signed_in) {
      notify('سجّل الدخول الأول عشان تلف العجلة', 'err');
      return;
    }
    if (spinned) {
      notify('لفة النهاردة خلصت — استناك بكرة', 'err');
      return;
    }
    setSpinning(true);
    setHit(false);
    // زحف بطيء 2.4 ثانية، بعدها اللفة الحقيقية 4 ثواني، وبعد الوقوف المؤشر بيهتز
    setPhase('creep');
    rotRef.current += 18;
    setRotation(rotRef.current);
    const creepDone = new Promise((res) => setTimeout(res, 2400));
    try {
      const { data, error } = await supabase.rpc('saree_loyalty_spin');
      if (error) throw error;
      const r = data as any;
      if (!r || !r.ok) {
        setPhase('idle');
        notify(String((r && r.message) || 'مش قادر ألف دلوقتي'), 'err');
        setSpinning(false);
        void load();
        return;
      }
      await creepDone;
      const seg = Math.max(0, Math.min(7, Number(r.segment) || 0));
      const base = Math.ceil(rotRef.current / 360) * 360;
      const target = base + 360 * 5 + ((360 - seg * 45) % 360);
      setPhase('spin');
      rotRef.current = target;
      setRotation(target);
      await new Promise((res) => setTimeout(res, 4050));
      setPhase('idle');
      setHit(true);
      window.setTimeout(() => setHit(false), 760);
      if (r.coupon) setSheet(r.coupon as LoyaltyCoupon);
      else notify('مبروك! كسبت ' + num(Number(r.points) || 0) + ' نقطة');
      pingLoyalty();
      void load();
    } catch {
      setPhase('idle');
      notify('مش قادر ألف دلوقتي — جرّب تاني', 'err');
    }
    setSpinning(false);
  };

  const redeem = async () => {
    if (!supabase || busy) return;
    if (!canRedeem) {
      if (weekUsed) notify('كوبونك الأسبوعي شغال — كوبون جديد بعد ' + weekFreeIn + ' أيام', 'err');
      else notify('محتاج 100 نقطة على الأقل', 'err');
      return;
    }
    setBusy(true);
    try {
      const { data, error } = await supabase.rpc('saree_loyalty_redeem');
      if (error) throw error;
      const r = data as any;
      if (!r || !r.ok) notify(String((r && r.message) || 'مش قادر أستبدل دلوقتي'), 'err');
      else if (r.coupon) setSheet(r.coupon as LoyaltyCoupon);
      pingLoyalty();
      void load();
    } catch {
      notify('مش قادر أستبدل دلوقتي — جرّب تاني', 'err');
    }
    setBusy(false);
  };

  const activeDays = state?.coupon ? daysLeft(state.coupon.expires_at) : 0;

  return createPortal(
    <div className={'s3c-screen s3c-dark'} data-app-theme={dark ? 'dark' : 'light'} role="dialog" aria-modal="true" aria-label="كرنفال سريع">
      <span className="s3c-rays" aria-hidden="true" />
      <Confetti />
      <div className="s3c-head" role="banner">
        <button type="button" className="s3c-back" aria-label="رجوع" onClick={() => (view === 'points' ? setView('wheel') : onClose())}>
          <svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true">
            <path d="M9 6l6 6-6 6" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" />
          </svg>
        </button>
        <div className="s3c-head-titles">
          <b>{view === 'wheel' ? 'كرنفال سريع' : 'نقاطي'}</b>
          <small>{view === 'wheel' ? 'لفتك اليومية على وشك تبدأ' : 'كل طلب بيقرّبك من كوبون'}</small>
        </div>
        {view === 'wheel' ? (
          <span className="s3c-pill">{spinned ? 'خلصت النهاردة' : 'مجاناً'}</span>
        ) : (
          <span className="s3c-pill s3c-pill-flame">
            {activeDays > 0 ? activeDays + ' أيام' : 'بدون كوبون'}
          </span>
        )}
      </div>

      <DayStrip />

      {failed && (
        <div className="s3c-alert">اللعبة مش متاحة دلوقتي — اتأكد من النت وجرّب تاني.</div>
      )}

      <div className="s3c-body" data-view={view}>
      {view === 'wheel' ? (
        <>
          <Wheel rotation={rotation} spinning={spinning} phase={phase} hit={hit} />
          <button type="button" className="s3c-btn s3c-btn-main s3c-btn-spin" disabled={spinning || spinned} onClick={() => void spin()}>
            <i>{spinned ? 'بكرة' : 'مجاناً'}</i>
            <span>{spinning ? 'بتلف…' : spinned ? 'لفة النهاردة خلصت' : 'لف العجلة دلوقتي'}</span>
          </button>
          <div className="s3c-stats">
            <div className="s3c-stat">
              <b>30 ج.م</b>
              <small>أعلى جائزة</small>
            </div>
            <div className="s3c-stat">
              <b>7 أيام</b>
              <small>صلاحية الكوبون</small>
            </div>
            <div className="s3c-stat">
              <b>100 ج.م</b>
              <small>أقل طلب</small>
            </div>
          </div>
          <button type="button" className="s3c-progress" onClick={() => setView('points')}>
            <span className="s3c-progress-head">
              <span className="s3c-progress-chip">
                {num(points)} <em>نقطة</em>
              </span>
              <span className="s3c-progress-text">
                <b>{points >= 100 ? 'تقدر تستبدل كوبون دلوقتي' : 'باقي ' + num(toNext) + ' نقطة للكوبون'}</b>
                <small>كل طلب بيجمع نقاط مع اللفة</small>
              </span>
            </span>
            <span className="s3c-bar">
              <i style={{ width: Math.min(100, Math.round((points / nextThreshold) * 100)) + '%' }} />
            </span>
          </button>
          <p className="s3c-foot">اللفة مجانية كل يوم · كوبون واحد في الأسبوع</p>
        </>
      ) : (
        <>
          <div className="s3c-balance">
            <div className="s3c-balance-row">
              <span className="s3c-balance-num">
                <b>{num(points)}</b>
                <small>نقطة</small>
              </span>
              <span className="s3c-balance-eq">
                <small>{points >= 100 ? 'تقدر تستبدل' : 'تساوي'}</small>
                <b>كوبون 10 ج.م</b>
              </span>
            </div>
            <span className="s3c-bar s3c-bar-lg">
              <i style={{ width: Math.min(100, Math.round((points / nextThreshold) * 100)) + '%' }} />
            </span>
            <div className="s3c-bar-labels">
              <span>0</span>
              <span>{num(points)}</span>
              <span>{num(nextThreshold)}</span>
            </div>
          </div>
          <PointsPath points={points} />
          <button
            type="button"
            className={'s3c-btn s3c-btn-main s3c-btn-redeem' + (canRedeem ? '' : ' is-off')}
            disabled={busy}
            onClick={() => void redeem()}
          >
            {points >= 100
              ? weekUsed
                ? 'كوبونك الأسبوعي شغال — بعد ' + weekFreeIn + ' أيام'
                : 'استبدل 100 نقطة بكوبون'
              : 'محتاج ' + num(100 - points) + ' نقطة كمان'}
          </button>
          <div className="s3c-stats">
            <div className="s3c-stat">
              <b>1 نقطة</b>
              <small>لكل 10 ج.م</small>
            </div>
            <div className="s3c-stat">
              <b>100 نقطة</b>
              <small>= كوبون 10 ج.م</small>
            </div>
            <div className="s3c-stat">
              <b>7 أيام</b>
              <small>صلاحية الكوبون</small>
            </div>
          </div>
          {state?.coupon && (
            <button type="button" className="s3c-mycoupon" onClick={() => setSheet(state.coupon as LoyaltyCoupon)}>
              <b dir="ltr">{state.coupon.code}</b>
              <small>
                {state.coupon.kind === 'percent'
                  ? 'خصم ' + money(state.coupon.value) + '%'
                  : 'خصم ' + money(state.coupon.value) + ' ج.م'}{' '}
                · باقي {daysLeft(state.coupon.expires_at)} أيام
              </small>
            </button>
          )}
        </>
      )}
      </div>

      {sheet && (
        <SareeCouponSheet
          coupon={sheet}
          onClose={() => setSheet(null)}
          onOrder={() => {
            setSheet(null);
            onOrder();
          }}
        />
      )}
    </div>,
    document.body
  );
}
