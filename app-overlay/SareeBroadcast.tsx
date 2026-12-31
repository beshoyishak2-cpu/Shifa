import { useCallback, useEffect, useMemo, useState } from 'react';
import type { SupabaseClient } from '@supabase/supabase-js';
import { supabase as appDb } from './lib/supabase';
import { isNativeApp, pickAdPhotoFile } from './lib/mobile';
import './saree-broadcast.css';

/* ============================================================
   532: «إشعار لكل العملاء» في لوحة الأدمن.
   - عنوان + نص + معاينة حية لشكل الإشعار على الموبايل.
   - كروت محفوظة (saree_notif_cards) أو رفع صورة كرت من الموبايل،
     بنفس مسار صور الإعلانات (bucket: product-images).
   - تأكيد قبل الإرسال بيقول كام عميل هيوصله، ومفيش إرسال بالغلط.
   - الإرسال عبر saree_broadcast_send: صف إشعار لكل عميل مسجّل،
     واللي قافل الإشعارات مستثنى، وبيرجع العدد.
   - سجل بسيط من saree_broadcasts: إيه اللي اتبعت، إمتى، وكام واحد.
   ============================================================ */

type Props = {
  db?: SupabaseClient | null;
  dark?: boolean;
  notify: (s: string, kind?: 'ok' | 'err') => void;
  notifyE: (s: string) => void;
};

type CardRow = { id: string; name: string; title: string; body: string; image_url: string | null; link_to: string | null };
type LogRow = { id: string; title: string; body: string; image_url: string | null; audience_count: number; created_at: string };

const MAX_MB = 8;
const UPLOAD_TIMEOUT_MS = 45000;

const TITLE_MAX = 60;
const BODY_MAX = 140;

export default function SareeBroadcast({ db, dark, notify, notifyE }: Props) {
  const sb = db || appDb;
  const [cards, setCards] = useState<CardRow[]>([]);
  const [log, setLog] = useState<LogRow[]>([]);
  const [audience, setAudience] = useState<number | null>(null);
  const [title, setTitle] = useState('');
  const [body, setBody] = useState('');
  const [imageUrl, setImageUrl] = useState('');
  const [linkTo, setLinkTo] = useState('');
  const [cardId, setCardId] = useState('');
  const [busy, setBusy] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [confirming, setConfirming] = useState(false);
  const [note, setNote] = useState('');

  const load = useCallback(async () => {
    if (!sb) return;
    try {
      const [c, l, a] = await Promise.all([
        sb.from('saree_notif_cards').select('id,name,title,body,image_url,link_to').order('created_at', { ascending: true }).limit(40),
        sb.from('saree_broadcasts').select('id,title,body,image_url,audience_count,created_at').order('created_at', { ascending: false }).limit(20),
        sb.rpc('saree_broadcast_audience'),
      ]);
      setCards(Array.isArray(c.data) ? (c.data as CardRow[]) : []);
      setLog(Array.isArray(l.data) ? (l.data as LogRow[]) : []);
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
        {!!imageUrl && (
          <button type="button" className="s3b-link" onClick={() => setImageUrl('')}>شيل صورة الكرت</button>
        )}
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
