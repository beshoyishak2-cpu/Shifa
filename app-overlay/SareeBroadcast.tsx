import { useCallback, useEffect, useMemo, useState } from 'react';
import type { SupabaseClient } from '@supabase/supabase-js';
import { supabase as appDb } from './lib/supabase';
import { isNativeApp, pickAdPhotoFile } from './lib/mobile';
import './saree-broadcast.css';

/* ============================================================
   532 + 534: «إشعار لكل العملاء» في لوحة الأدمن.
   - عنوان + نص + معاينة حية لشكل الإشعار على الموبايل.
   - كروت محفوظة (saree_notif_cards) أو رفع صورة كرت من الموبايل.
   - تأكيد قبل الإرسال بيقول كام عميل هيوصله.
   - جدولة: مواعيد يدوية (ساعة ودقيقة، أقصى ٦ في اليوم)، من تاريخ لتاريخ،
     تشغيل/إيقاف. السيرفر بيبعت لوحده (saree_broadcast_tick كل ٥ دقايق).
   - سجل بسيط من saree_broadcasts.
   ============================================================ */

type Props = {
  db?: SupabaseClient | null;
  dark?: boolean;
  notify: (s: string, kind?: 'ok' | 'err') => void;
  notifyE: (s: string) => void;
};

type CardRow = { id: string; name: string; title: string; body: string; image_url: string | null; link_to: string | null };
type LogRow = { id: string; title: string; body: string; image_url: string | null; audience_count: number; created_at: string };
type PlanRow = {
  id: string; title: string; body: string; image_url: string | null; link_to: string | null;
  times: string[]; start_date: string; end_date: string | null; is_active: boolean;
};

const MAX_MB = 8;
const UPLOAD_TIMEOUT_MS = 45000;
const TITLE_MAX = 60;
const BODY_MAX = 140;
const MAX_TIMES = 6;

const todayISO = () => new Date().toISOString().slice(0, 10);
const addDaysISO = (days: number) => new Date(Date.now() + days * 86400000).toISOString().slice(0, 10);
const hhmm = (t: string) => String(t || '').slice(0, 5);

function nextSlot(plan: PlanRow): Date | null {
  if (!plan.is_active || !Array.isArray(plan.times) || !plan.times.length) return null;
  const start = new Date(plan.start_date + 'T00:00:00');
  const end = plan.end_date ? new Date(plan.end_date + 'T23:59:59') : null;
  const now = new Date();
  const list = [...plan.times].sort();
  for (let d = 0; d < 60; d++) {
    const day = new Date(now.getFullYear(), now.getMonth(), now.getDate() + d);
    if (day < new Date(start.getFullYear(), start.getMonth(), start.getDate())) continue;
    if (end && day > end) break;
    for (const t of list) {
      const [h, m] = hhmm(t).split(':').map((x) => Number(x));
      if (!Number.isFinite(h)) continue;
      const slot = new Date(day.getFullYear(), day.getMonth(), day.getDate(), h, m || 0, 0, 0);
      if (slot.getTime() > now.getTime() + 60000) return slot;
    }
  }
  return null;
}

function whenAr(d: Date): string {
  const now = new Date();
  const sameDay = d.toDateString() === now.toDateString();
  const tmrw = new Date(now.getTime() + 86400000).toDateString() === d.toDateString();
  const time = d.toLocaleTimeString('ar-EG-u-nu-latn', { hour: 'numeric', minute: '2-digit' });
  if (sameDay) return 'النهاردة ' + time;
  if (tmrw) return 'بكرة ' + time;
  return d.toLocaleDateString('ar-EG-u-nu-latn', { day: 'numeric', month: 'short' }) + ' · ' + time;
}

export default function SareeBroadcast({ db, dark, notify, notifyE }: Props) {
  const sb = db || appDb;
  const [cards, setCards] = useState<CardRow[]>([]);
  const [log, setLog] = useState<LogRow[]>([]);
  const [plans, setPlans] = useState<PlanRow[]>([]);
  const [audience, setAudience] = useState<number | null>(null);
  const [title, setTitle] = useState('');
  const [body, setBody] = useState('');
  const [imageUrl, setImageUrl] = useState('');
  const [linkTo, setLinkTo] = useState('');
  const [cardId, setCardId] = useState('');
  const [times, setTimes] = useState<string[]>([]);
  const [timeDraft, setTimeDraft] = useState('10:00');
  const [startDate, setStartDate] = useState(todayISO());
  const [endDate, setEndDate] = useState(addDaysISO(7));
  const [planOn, setPlanOn] = useState(false);
  const [busy, setBusy] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [confirming, setConfirming] = useState(false);
  const [note, setNote] = useState('');

  const load = useCallback(async () => {
    if (!sb) return;
    try {
      const [c, l, p, a] = await Promise.all([
        sb.from('saree_notif_cards').select('id,name,title,body,image_url,link_to').order('created_at', { ascending: true }).limit(40),
        sb.from('saree_broadcasts').select('id,title,body,image_url,audience_count,created_at').order('created_at', { ascending: false }).limit(20),
        sb.from('saree_broadcast_plans').select('id,title,body,image_url,link_to,times,start_date,end_date,is_active').order('created_at', { ascending: false }).limit(20),
        sb.rpc('saree_broadcast_audience'),
      ]);
      setCards(Array.isArray(c.data) ? (c.data as CardRow[]) : []);
      setLog(Array.isArray(l.data) ? (l.data as LogRow[]) : []);
      setPlans(Array.isArray(p.data) ? (p.data as PlanRow[]) : []);
      const n = Number((a as any)?.data);
      setAudience(Number.isFinite(n) ? n : null);
    } catch {
      setNote('مش قادر أحمّل بيانات الشاشة — جرّب تحديث الصفحة.');
    }
  }, [sb]);

  useEffect(() => { void load(); }, [load]);

  const pickCard = (c: CardRow) => {
    setCardId(c.id);
    setTitle(c.title || '');
    setBody(c.body || '');
    setImageUrl(c.image_url || '');
    setLinkTo(c.link_to || '');
    setConfirming(false);
  };

  const upload = async () => {
    if (!sb || uploading) return;
    setUploading(true);
    try {
      let blob: Blob | null = null;
      let type = 'image/jpeg';
      let ext = 'jpg';
      if (isNativeApp()) {
        const picked = await pickAdPhotoFile();
        if (!picked) { setUploading(false); return; }
        blob = picked.blob;
        type = picked.type || 'image/jpeg';
        ext = type.includes('png') ? 'png' : type.includes('webp') ? 'webp' : 'jpg';
      } else {
        const input = document.getElementById('s3b-file') as HTMLInputElement | null;
        const f = input?.files?.[0];
        if (!f) { notify('اختار صورة الأول', 'err'); setUploading(false); return; }
        blob = f;
        type = f.type || 'image/jpeg';
        ext = type.includes('png') ? 'png' : type.includes('webp') ? 'webp' : 'jpg';
      }
      if (blob.size / (1024 * 1024) > MAX_MB) {
        notifyE('الصورة أكبر من ' + MAX_MB + ' ميجا — اختار صورة أصغر');
        setUploading(false);
        return;
      }
      const path = 'notif-cards/' + crypto.randomUUID() + '.' + ext;
      const up = sb.storage.from('product-images').upload(path, blob, { contentType: type, upsert: false, cacheControl: '3600' });
      const timeout = new Promise<{ error: any }>((res) => setTimeout(() => res({ error: new Error('timeout') }), UPLOAD_TIMEOUT_MS));
      const { error } = (await Promise.race([up, timeout])) as any;
      if (error) throw new Error(String(error.message || 'upload failed'));
      const url = sb.storage.from('product-images').getPublicUrl(path).data.publicUrl;
      setImageUrl(url);
      notify('الصورة اترفعت — احفظها كرت لو عايزها تتكرر');
    } catch (e) {
      notifyE('تعذر رفع الصورة: ' + (e instanceof Error ? e.message : String(e)));
    }
    setUploading(false);
  };

  const saveCard = async () => {
    if (!sb || busy) return;
    if (!title.trim() || !body.trim()) { notify('اكتب العنوان والنص الأول', 'err'); return; }
    setBusy(true);
    try {
      const { error } = await sb.from('saree_notif_cards').insert({
        name: title.trim().slice(0, 40),
        title: title.trim(),
        body: body.trim(),
        image_url: imageUrl || null,
        link_to: linkTo || null,
      });
      if (error) throw error;
      notify('الكرت اتحفظ');
      void load();
    } catch (e) {
      notifyE('مش قادر أحفظ الكرت: ' + (e instanceof Error ? e.message : String(e)));
    }
    setBusy(false);
  };

  const addTime = () => {
    const t = hhmm(timeDraft);
    if (!/^\d{2}:\d{2}$/.test(t)) { notify('اختار ميعاد صحيح', 'err'); return; }
    if (times.includes(t)) { notify('الميعاد ده مضاف خلاص', 'err'); return; }
    if (times.length >= MAX_TIMES) { notify('أقصى حد ' + MAX_TIMES + ' مواعيد في اليوم', 'err'); return; }
    setTimes([...times, t].sort());
  };

  const savePlan = async () => {
    if (!sb || busy) return;
    if (!title.trim() || !body.trim()) { notify('اكتب العنوان والنص الأول', 'err'); return; }
    if (!times.length) { notify('ضيف ميعاد واحد على الأقل', 'err'); return; }
    if (!startDate) { notify('اختار تاريخ البداية', 'err'); return; }
    if (endDate && endDate < startDate) { notify('تاريخ النهاية قبل البداية', 'err'); return; }
    setBusy(true);
    try {
      const { error } = await sb.from('saree_broadcast_plans').insert({
        title: title.trim(),
        body: body.trim(),
        image_url: imageUrl || null,
        link_to: linkTo || null,
        times,
        start_date: startDate,
        end_date: endDate || null,
        is_active: planOn,
      });
      if (error) throw error;
      notify(planOn ? 'الخطة اتحفظت وشغالة' : 'الخطة اتحفظت (موقوفة)');
      void load();
    } catch (e) {
      notifyE('مش قادر أحفظ الخطة: ' + (e instanceof Error ? e.message : String(e)));
    }
    setBusy(false);
  };

  const togglePlan = async (p: PlanRow) => {
    if (!sb || busy) return;
    setBusy(true);
    try {
      const { error } = await sb.from('saree_broadcast_plans').update({ is_active: !p.is_active, updated_at: new Date().toISOString() }).eq('id', p.id);
      if (error) throw error;
      void load();
    } catch (e) {
      notifyE('مش قادر أغيّر حالة الخطة: ' + (e instanceof Error ? e.message : String(e)));
    }
    setBusy(false);
  };

  const removePlan = async (p: PlanRow) => {
    if (!sb || busy) return;
    if (!window.confirm('تحذف خطة «' + p.title + '»؟ مش هتبعت تاني.')) return;
    setBusy(true);
    try {
      const { error } = await sb.from('saree_broadcast_plans').delete().eq('id', p.id);
      if (error) throw error;
      notify('الخطة اتحذفت');
      void load();
    } catch (e) {
      notifyE('مش قادر أحذف الخطة: ' + (e instanceof Error ? e.message : String(e)));
    }
    setBusy(false);
  };

  const send = async () => {
    if (!sb || busy) return;
    if (!title.trim() || !body.trim()) { notify('اكتب العنوان والنص الأول', 'err'); return; }
    setBusy(true);
    try {
      const { data, error } = await sb.rpc('saree_broadcast_send', {
        p_title: title.trim(),
        p_body: body.trim(),
        p_image_url: imageUrl || null,
        p_link_to: linkTo || null,
      });
      if (error) throw error;
      const r: any = data;
      if (!r || !r.ok) throw new Error(String((r && r.message) || 'مش قادر أبعت'));
      notify('الإشعار اتبعت لـ ' + Number(r.count || 0) + ' عميل');
      setConfirming(false);
      void load();
    } catch (e) {
      notifyE('مش قادر أبعت: ' + (e instanceof Error ? e.message : String(e)));
    }
    setBusy(false);
  };

  const previewTitle = title.trim() || 'عنوان الإشعار';
  const previewBody = body.trim() || 'نص الإشعار بيظهر هنا';
  const canSend = !!title.trim() && !!body.trim() && !busy;
  const cardList = useMemo(() => cards.slice(0, 12), [cards]);

  return (
    <div className="s3b" data-dk={dark ? '1' : '0'}>
      <div className="s3b-top">
        <b>إشعار لكل العملاء</b>
        <span>بيوصل على الموبايل حتى لو التطبيق مقفول</span>
      </div>

      {note && <div className="s3b-note">{note}</div>}

      <section className="s3b-card">
        <b>الكرت</b>
        <div className="s3b-cards">
          {cardList.map((c) => (
            <button key={c.id} type="button" className={'s3b-th' + (cardId === c.id ? ' on' : '')} onClick={() => pickCard(c)}>
              {c.image_url ? <img src={c.image_url} alt="" /> : <span className="s3b-thph">🔔</span>}
              <i>{c.name || c.title}</i>
            </button>
          ))}
          <button type="button" className="s3b-add" onClick={() => void upload()} disabled={uploading}>
            {uploading ? '…' : '+'}
          </button>
        </div>
        <span className="s3b-muted">اختار كرت جاهز، أو ارفع صورة كرت جديد من الموبايل (1024×512)، بنفس طريقة صور الإعلانات.</span>
        {!isNativeApp() && <input id="s3b-file" type="file" accept="image/*" className="s3b-file" onChange={() => void upload()} />}
        {!!imageUrl && <button type="button" className="s3b-link" onClick={() => setImageUrl('')}>شيل صورة الكرت</button>}
      </section>

      <section className="s3b-card">
        <b>الرسالة</b>
        <label className="s3b-field">
          <i>العنوان</i>
          <input value={title} maxLength={TITLE_MAX} onChange={(e) => { setTitle(e.target.value); setConfirming(false); }} placeholder="مثال: لف العجلة واكسب" />
          <small>{title.length}/{TITLE_MAX}</small>
        </label>
        <label className="s3b-field">
          <i>نص الرسالة</i>
          <textarea value={body} maxLength={BODY_MAX} rows={2} onChange={(e) => { setBody(e.target.value); setConfirming(false); }} placeholder="سطر قصير يوضّح اللي عايزه" />
          <small>{body.length}/{BODY_MAX}</small>
        </label>
        <label className="s3b-field">
          <i>لو العميل دوس على الإشعار</i>
          <select value={linkTo} onChange={(e) => setLinkTo(e.target.value)}>
            <option value="">يفتح التطبيق زي ما هو</option>
            <option value="carnival">يفتح العجلة</option>
          </select>
        </label>
        <div className="s3b-row">
          <button type="button" className="s3b-btn" onClick={() => void saveCard()} disabled={busy}>حفظ ككرت</button>
        </div>
      </section>

      <section className="s3b-card">
        <b>الجدولة</b>
        <span className="s3b-muted">السيرفر بيبعت لوحده في المواعيد دي، من غير ما التطبيق يبقى مفتوح.</span>
        <div className="s3b-times">
          {!times.length && <span className="s3b-muted">مفيش مواعيد لسه.</span>}
          {times.map((t) => (
            <span className="s3b-time" key={t}>
              {t}
              <button type="button" aria-label={'شيل ميعاد ' + t} onClick={() => setTimes(times.filter((x) => x !== t))}>×</button>
            </span>
          ))}
        </div>
        <div className="s3b-row">
          <input type="time" className="s3b-timeinput" value={timeDraft} onChange={(e) => setTimeDraft(e.target.value)} />
          <button type="button" className="s3b-btn" onClick={addTime} disabled={times.length >= MAX_TIMES}>ضيف ميعاد</button>
        </div>
        <div className="s3b-row">
          <label className="s3b-field" style={{ flex: 1 }}>
            <i>من تاريخ</i>
            <input type="date" value={startDate} onChange={(e) => setStartDate(e.target.value)} />
          </label>
          <label className="s3b-field" style={{ flex: 1 }}>
            <i>لتاريخ</i>
            <input type="date" value={endDate} onChange={(e) => setEndDate(e.target.value)} />
          </label>
        </div>
        <label className="s3b-switch">
          <input type="checkbox" checked={planOn} onChange={(e) => setPlanOn(e.target.checked)} />
          <span>{planOn ? 'الخطة هتشتغل أول ما تحفظها' : 'الخطة هتتحفظ موقوفة'}</span>
        </label>
        <div className="s3b-row">
          <button type="button" className="s3b-btn" onClick={() => void savePlan()} disabled={busy || !times.length}>حفظ خطة مجدولة</button>
        </div>
      </section>

      <section className="s3b-card">
        <b>المعاينة</b>
        <div className="s3b-prev">
          <div className="s3b-phead">
            <span className="s3b-pico" />
            <span className="s3b-papp">سريع</span>
            <span className="s3b-pwhen">• الآن</span>
          </div>
          <div className="s3b-pbody">
            {!!imageUrl && <span className="s3b-pthumb"><img src={imageUrl} alt="" /></span>}
            <span className="s3b-ptxt">
              <span className="s3b-ptitle">{previewTitle}</span>
              <span className="s3b-psub">{previewBody}</span>
            </span>
          </div>
        </div>
        <span className="s3b-muted">دي شكل الإشعار اللي العميل هيشوفه على شاشة القفل، والتطبيق مقفول كمان.</span>
      </section>

      <section className="s3b-card">
        <b>قبل الإرسال</b>
        <div className="s3b-aud">
          <b>{audience === null ? '—' : audience}</b>
          <span>عميل هيوصله الإشعار<br />اللي قافل الإشعارات مش هيوصله حاجة</span>
        </div>
        {!confirming ? (
          <button type="button" className="s3b-send" disabled={!canSend} onClick={() => setConfirming(true)}>إرسال لكل العملاء</button>
        ) : (
          <>
            <button type="button" className="s3b-send danger" disabled={busy} onClick={() => void send()}>
              {busy ? 'بيبعت…' : 'تأكيد الإرسال لـ ' + (audience === null ? '' : audience) + ' عميل'}
            </button>
            <button type="button" className="s3b-cancel" onClick={() => setConfirming(false)}>إلغاء</button>
          </>
        )}
        <span className="s3b-muted">مفيش إرسال غير بعد التأكيد ده، ومفيش رجوع بعد الإرسال.</span>
      </section>

      {!!plans.length && (
        <section className="s3b-card">
          <b>الخطط المجدولة</b>
          {plans.map((p) => {
            const next = nextSlot(p);
            return (
              <div className="s3b-plan" key={p.id}>
                <span className="s3b-planmain">
                  <b>{p.title}</b>
                  <small>{p.times.map(hhmm).join(' · ')} · من {p.start_date}{p.end_date ? ' لـ ' + p.end_date : ''}</small>
                  <small>{p.is_active ? (next ? 'الجاي: ' + whenAr(next) : 'مفيش ميعاد جاي في المدى ده') : 'موقوفة'}</small>
                </span>
                <span className="s3b-planact">
                  <button type="button" className={'s3b-toggle' + (p.is_active ? ' on' : '')} aria-pressed={p.is_active} onClick={() => void togglePlan(p)} disabled={busy}>
                    {p.is_active ? 'شغالة' : 'موقوفة'}
                  </button>
                  <button type="button" className="s3b-del" onClick={() => void removePlan(p)} disabled={busy}>حذف</button>
                </span>
              </div>
            );
          })}
        </section>
      )}

      <section className="s3b-card">
        <b>السجل</b>
        {!log.length && <span className="s3b-muted">لسه مفيش إشعارات اتبعتت.</span>}
        {log.map((r) => (
          <div className="s3b-log" key={r.id}>
            <span className="s3b-logico">🔔</span>
            <span className="s3b-logtxt">
              <b>{r.title}</b>
              <small>{new Date(r.created_at).toLocaleString('ar-EG-u-nu-latn', { day: 'numeric', month: 'short', hour: 'numeric', minute: '2-digit' })}</small>
            </span>
            <span className="s3b-logn">{r.audience_count}</span>
          </div>
        ))}
      </section>
    </div>
  );
}
