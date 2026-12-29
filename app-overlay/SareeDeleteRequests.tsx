import { useEffect, useState } from 'react';
import { supabase } from './lib/supabase';

// 511: طلبات حذف الحساب في لوحة الإدارة.
// العميل بيسجّل طلب من «ملفي الشخصي»، والإدارة بتعتمده أو ترفضه من هنا.
// الاعتماد مش بيمسح أي بيانات — بيغيّر حالة الطلب بس، والحذف الفعلي يدوي.

type Row = {
  id: string;
  user_id: string;
  full_name: string | null;
  phone: string | null;
  reason: string | null;
  status: string;
  created_at: string;
  reviewed_at: string | null;
};

const LABEL: Record<string, string> = { pending: 'مستني المراجعة', approved: 'تم الاعتماد', rejected: 'مرفوض' };

export default function SareeDeleteRequests({ userId, notify }: { userId: string | null; notify: (s: string, k?: 'ok' | 'err') => void }) {
  const [rows, setRows] = useState<Row[]>([]);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState('');

  const load = async () => {
    if (!supabase) { setLoading(false); return; }
    const { data, error } = await supabase
      .from('saree_account_deletion_requests')
      .select('id,user_id,full_name,phone,reason,status,created_at,reviewed_at')
      .order('created_at', { ascending: false })
      .limit(50);
    setLoading(false);
    if (error) { notify('تعذر تحميل طلبات حذف الحساب', 'err'); return; }
    setRows((data || []) as Row[]);
  };

  useEffect(() => { void load(); }, []);

  const decide = async (row: Row, status: 'approved' | 'rejected') => {
    if (!supabase || busy) return;
    setBusy(row.id);
    const { error } = await supabase
      .from('saree_account_deletion_requests')
      .update({ status, reviewed_at: new Date().toISOString(), reviewed_by: userId })
      .eq('id', row.id);
    setBusy('');
    if (error) { notify('تعذر تحديث الطلب — جرّب تاني', 'err'); return; }
    setRows((v) => v.map((x) => (x.id === row.id ? { ...x, status, reviewed_at: new Date().toISOString() } : x)));
    notify(status === 'approved' ? 'تم اعتماد الطلب — الحذف الفعلي يدوي من قاعدة البيانات' : 'تم رفض الطلب', 'ok');
  };

  return (
    <section className="panel saree-admin-delete-requests" dir="rtl">
      <div className="section-title"><h2>طلبات حذف الحساب</h2></div>
      <p className="muted">الاعتماد مش بيمسح أي بيانات — بيغيّر حالة الطلب بس. الحذف الفعلي بيتعمل يدوي بعد التواصل مع العميل.</p>
      {loading && <p className="muted">بنجيب الطلبات…</p>}
      {!loading && rows.length === 0 && <p className="muted">مفيش طلبات حذف.</p>}
      {rows.map((r) => (
        <article className="order-card" key={r.id}>
          <div className="order-top">
            <b>{r.full_name || 'عميل'}</b>
            <span className={'status' + (r.status === 'approved' ? ' success' : '')}>{LABEL[r.status] || r.status}</span>
          </div>
          {r.phone && <p><bdi dir="ltr" className="s3-ltr">{r.phone}</bdi></p>}
          <p>{new Date(r.created_at).toLocaleString('ar-EG-u-nu-latn')}</p>
          {r.reason && <p>السبب: {r.reason}</p>}
          {r.status === 'pending' && (
            <div className="order-actions">
              <button type="button" className="primary small" disabled={busy === r.id} onClick={() => void decide(r, 'approved')}>اعتماد الطلب</button>
              <button type="button" className="outline small" disabled={busy === r.id} onClick={() => void decide(r, 'rejected')}>رفض</button>
            </div>
          )}
        </article>
      ))}
    </section>
  );
}
