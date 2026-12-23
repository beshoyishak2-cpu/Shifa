# 355: شاشة «عناويني» للعميل بالتصميم اللي اتختار (معاينة ١) — لستة كروت + شيت إضافة/تعديل
# بند «عناويني» في قايمة الحساب بيفتح الشاشة دي، والحذف بيمشي على saree_delete_addresses
# (بيمسح فعليًا ولو العنوان مستخدم في طلب قديم بيأرشفه)، والافتراضي بيتزامن مع الشيك أوت.
from pathlib import Path

APP = Path('src/App.tsx')
CSS = Path('src/style.css')
COMP = Path('src/SareeAddresses.tsx')

s = APP.read_text(encoding='utf-8')
if 'SareeAddresses' in s:
    print('addresses 355: already applied')
    raise SystemExit(0)

COMPONENT = r'''import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import { ArrowLeft, Briefcase, Home, MapPin, Pencil, Plus, Star, Trash2, Crosshair, UserRound } from 'lucide-react';
import { sareeConfirm } from './sareeDialog';
import { supabase } from './lib/supabase';
import { SareeMapPick } from './SareeVillage';
import { cityAreaList, cityName } from './lib/city';

export type SavedAddressRow = {
  id: string;
  label: string;
  area: string;
  street: string;
  landmark: string;
  unit: string;
  lat: number | null;
  lng: number | null;
  def: boolean;
};

const KINDS = ['المنزل', 'العمل', 'عنوان آخر'];
const KEY_SAVED = 'saree3:saved-addresses';
const KEY_SEL = 'saree3:selected-address';

const kindOf = (label: string) => (label === 'المنزل' ? 'home' : label === 'العمل' ? 'work' : 'other');

function mapRow(r: any): SavedAddressRow {
  return {
    id: String(r.id || ''),
    label: String(r.label || 'المنزل'),
    area: String(r.area || ''),
    street: String(r.street || ''),
    landmark: String(r.landmark || ''),
    unit: String(r.unit_details || ''),
    lat: typeof r.latitude === 'number' ? r.latitude : null,
    lng: typeof r.longitude === 'number' ? r.longitude : null,
    def: Boolean(r.is_default),
  };
}

const sortRows = (rows: SavedAddressRow[]) =>
  [...rows].sort((a, b) => (b.def ? 1 : 0) - (a.def ? 1 : 0));

const localShape = (a: SavedAddressRow) => ({
  id: a.id, label: a.label, area: a.area, street: a.street,
  landmark: a.landmark, unit: a.unit, lat: a.lat, lng: a.lng, def: a.def,
});

/** الافتراضي هو اللي بيتحط لوحده في الشيك أوت: بنزامن الاختيار المحلي معاه. */
function syncCheckoutDefault(rows: SavedAddressRow[]) {
  const d = rows.find((a) => a.def);
  if (!d) return;
  try {
    let chosenId = '';
    try { chosenId = String(JSON.parse(localStorage.getItem(KEY_SEL) || 'null')?.id || ''); } catch { chosenId = ''; }
    if (chosenId === d.id) return;
    localStorage.setItem(KEY_SEL, JSON.stringify(localShape(d)));
    window.dispatchEvent(new CustomEvent('saree3:address-selected', { detail: localShape(d) }));
  } catch { /* التخزين المحلي مش متاح: الشاشة بتشتغل من الحساب */ }
}

function syncSavedList(rows: SavedAddressRow[]) {
  try { localStorage.setItem(KEY_SAVED, JSON.stringify(rows.map(localShape))); } catch { /* */ }
}

type Props = {
  onClose: () => void;
  onProfile?: () => void;
  onLogin?: () => void;
  notify: (msg: string, kind?: 'ok' | 'err') => void;
  signedIn: boolean;
};

export default function SareeAddresses({ onClose, onProfile, onLogin, notify, signedIn }: Props) {
  const [rows, setRows] = useState<SavedAddressRow[]>([]);
  const [loading, setLoading] = useState(true);
  const [busyId, setBusyId] = useState('');
  const [sheet, setSheet] = useState<{ mode: 'add' | 'edit'; row: SavedAddressRow } | null>(null);
  const alive = useRef(true);

  const load = useCallback(async () => {
    if (!supabase || !signedIn) { setRows([]); setLoading(false); return; }
    const sel = 'id,label,area,street,landmark,unit_details,latitude,longitude,is_default';
    let data: any[] | null = null;
    const first = await supabase.from('customer_addresses').select(sel).is('archived_at', null).order('created_at', { ascending: false });
    if (first.error) {
      const second = await supabase.from('customer_addresses').select(sel).order('created_at', { ascending: false });
      data = (second.data as any[]) || [];
    } else {
      data = (first.data as any[]) || [];
    }
    if (!alive.current) return;
    const list = sortRows(data.map(mapRow));
    setRows(list);
    setLoading(false);
    syncSavedList(list);
    syncCheckoutDefault(list);
  }, [signedIn]);

  useEffect(() => {
    alive.current = true;
    void load();
    return () => { alive.current = false; };
  }, [load]);

  const openAdd = () => setSheet({
    mode: 'add',
    row: { id: '', label: rows.length ? 'عنوان آخر' : 'المنزل', area: '', street: '', landmark: '', unit: '', lat: null, lng: null, def: rows.length === 0 },
  });
  const openEdit = (a: SavedAddressRow) => setSheet({ mode: 'edit', row: { ...a } });

  const remove = async (a: SavedAddressRow) => {
    const title = 'حذف عنوان «' + a.label + ' - ' + (a.street || a.area) + '»؟';
    if (!(await sareeConfirm(title, true))) return;
    setBusyId(a.id);
    try {
      if (!supabase) throw new Error('مش متصل بالسيرفر');
      const { error } = await supabase.rpc('saree_delete_addresses', { p_ids: [a.id] });
      if (error) throw error;
      const rest = rows.filter((x) => x.id !== a.id);
      if (a.def && rest.length) {
        const next = sortRows(rest)[0];
        await supabase.rpc('saree_set_default_address', { p_id: next.id });
        rest.forEach((x) => { x.def = x.id === next.id; });
      }
      const list = sortRows(rest);
      setRows(list);
      syncSavedList(list);
      syncCheckoutDefault(list);
      notify('تم حذف العنوان');
    } catch (e: any) {
      notify('مقدرناش نحذف العنوان: ' + String(e?.message || e), 'err');
    } finally { setBusyId(''); }
  };

  const save = async (row: SavedAddressRow) => {
    if (!row.street.trim() && !row.area.trim()) { notify('اكتب المنطقة أو اسم الشارع', 'err'); return; }
    if (row.lat === null || row.lng === null) { notify('حدد مكانك على الخريطة أو بالـ GPS الأول', 'err'); return; }
    if (!supabase) { notify('مش متصل بالسيرفر', 'err'); return; }
    setBusyId('save');
    try {
      const { data: userData } = await supabase.auth.getUser();
      const uid = userData?.user?.id;
      if (!uid) throw new Error('سجّل الدخول الأول');
      const id = row.id || (globalThis.crypto?.randomUUID?.() || String(Date.now()));
      const body: any = {
        id,
        customer_id: uid,
        label: row.label,
        area: row.area || cityName(),
        street: row.street,
        address_text: [row.area, row.street, row.landmark, row.unit].map((x) => String(x || '').trim()).filter(Boolean).join(' - '),
        landmark: row.landmark || null,
        unit_details: row.unit || null,
        latitude: row.lat,
        longitude: row.lng,
        is_default: Boolean(row.def) || rows.length === 0,
        city: cityName(),
      };
      const { error } = await supabase.from('customer_addresses').upsert(body, { onConflict: 'id' });
      if (error) throw error;
      if (body.is_default) await supabase.rpc('saree_set_default_address', { p_id: id });
      setSheet(null);
      await load();
      notify(row.id ? 'تم تعديل العنوان' : 'تم إضافة العنوان');
    } catch (e: any) {
      notify('مقدرناش نحفظ العنوان: ' + String(e?.message || e), 'err');
    } finally { setBusyId(''); }
  };

  const makeDefault = async (a: SavedAddressRow) => {
    if (!supabase) return;
    setBusyId(a.id);
    try {
      const { error } = await supabase.rpc('saree_set_default_address', { p_id: a.id });
      if (error) throw error;
      const list = sortRows(rows.map((x) => ({ ...x, def: x.id === a.id })));
      setRows(list);
      syncSavedList(list);
      syncCheckoutDefault(list);
      notify('بقى «' + a.label + '» هو العنوان الافتراضي');
    } catch (e: any) {
      notify('مقدرناش نغيّر الافتراضي: ' + String(e?.message || e), 'err');
    } finally { setBusyId(''); }
  };

  const areas = useMemo(() => {
    try { return cityAreaList().map((a) => a.name).filter(Boolean); } catch { return [] as string[]; }
  }, []);

  const title = rows.length === 1 ? 'عنوان واحد' : rows.length === 2 ? 'عنوانين' : rows.length ? arCount(rows.length) : 'مفيش عناوين';

  return (
    <div className="s3ad-screen" dir="rtl">
      <header className="s3ad-head">
        <button className="s3ad-back" onClick={onClose} aria-label="رجوع"><ArrowLeft size={20} /></button>
        <h1>عناويني</h1>
        {onProfile ? <button className="s3ad-acc" onClick={onProfile} aria-label="بياناتي"><UserRound size={18} /></button> : null}
      </header>

      <div className="s3ad-body">
        <div className="s3ad-topline"><span className="s3ad-cnt">{title}</span></div>
        <p className="s3ad-sub">اختار العنوان الافتراضي، وهو اللي بيتحط لوحده في الشيك أوت.</p>

        {!signedIn ? (
          <div className="s3ad-empty">
            <MapPin size={26} />
            <b>سجّل دخولك الأول</b>
            <small>عشان نحفظ عناوينك على حسابك وتلاقيها على أي موبايل.</small>
            {onLogin ? <button className="s3ad-login" onClick={onLogin}>تسجيل الدخول</button> : null}
          </div>
        ) : loading ? (
          <div className="s3ad-loading">بنجيب عناوينك…</div>
        ) : rows.length === 0 ? (
          <div className="s3ad-empty">
            <MapPin size={26} />
            <b>لسه مفيش عناوين</b>
            <small>ضيف عنوان البيت أو الشغل مرة واحدة، وبعدها بتطلب في ثانية.</small>
          </div>
        ) : (
          rows.map((a) => {
            const kind = kindOf(a.label);
            const Icon = kind === 'home' ? Home : kind === 'work' ? Briefcase : MapPin;
            return (
              <article className={'s3ad-card' + (a.def ? ' def' : '')} key={a.id}>
                <div className="s3ad-top">
                  <span className={'s3ad-ico' + (kind === 'work' ? ' blue' : kind === 'other' ? ' gray' : '')}><Icon size={17} /></span>
                  <div className="s3ad-name">
                    <b>{a.label}</b>
                    {a.unit ? <small>{a.unit}</small> : a.landmark ? <small>{a.landmark}</small> : null}
                  </div>
                  {a.def ? <span className="s3ad-badge"><Star size={10} /> الافتراضي</span> : <button className="s3ad-mkdef" disabled={busyId === a.id} onClick={() => void makeDefault(a)}>خليه افتراضي</button>}
                </div>
                <div className="s3ad-addr">
                  <b>{[a.area, a.street].filter(Boolean).join(' · ') || 'بدون تفاصيل'}</b>
                  {[a.unit, a.landmark].filter(Boolean).length ? <span>{[a.unit, a.landmark].filter(Boolean).join(' · ')}</span> : null}
                </div>
                <div className="s3ad-act">
                  <button className="s3ad-btn" onClick={() => openEdit(a)}><Pencil size={14} /> تعديل</button>
                  <button className="s3ad-btn del" disabled={busyId === a.id} onClick={() => void remove(a)}><Trash2 size={14} /> حذف</button>
                </div>
              </article>
            );
          })
        )}

        {signedIn ? <button className="s3ad-add" onClick={openAdd}><Plus size={17} /> إضافة عنوان</button> : null}
        <div className="s3ad-note">العنوان اللي عليه «الافتراضي» هو اللي بيتحط لوحده وقت الطلب — وتقدر تغيّره من «تعديل».</div>
      </div>

      {sheet ? <AddressSheet
        initial={sheet.row}
        mode={sheet.mode}
        areas={areas}
        saving={busyId === 'save'}
        onClose={() => setSheet(null)}
        onSave={(r) => void save(r)}
      /> : null}
    </div>
  );
}

function arCount(n: number) {
  const names = ['', 'عنوان واحد', 'عنوانين', 'تلات عناوين', 'أربع عناوين', 'خمس عناوين', 'ست عناوين', 'سبع عناوين', 'تمن عناوين', 'تسع عناوين', 'عشر عناوين'];
  return names[n] || (n + ' عنوان');
}

function AddressSheet({ initial, mode, areas, saving, onClose, onSave }: {
  initial: SavedAddressRow;
  mode: 'add' | 'edit';
  areas: string[];
  saving: boolean;
  onClose: () => void;
  onSave: (r: SavedAddressRow) => void;
}) {
  const [row, setRow] = useState<SavedAddressRow>(initial);
  const [showMap, setShowMap] = useState(initial.lat !== null && initial.lng !== null);
  const [gps, setGps] = useState(false);
  const patch = (p: Partial<SavedAddressRow>) => setRow((v) => ({ ...v, ...p }));

  const locate = () => {
    if (!navigator.geolocation) return;
    setGps(true);
    navigator.geolocation.getCurrentPosition(
      (p) => { patch({ lat: p.coords.latitude, lng: p.coords.longitude }); setShowMap(true); setGps(false); },
      () => setGps(false),
      { enableHighAccuracy: true, timeout: 20000, maximumAge: 0 },
    );
  };

  return (
    <div className="s3ad-ovl" onClick={onClose}>
      <div className="s3ad-sheet" onClick={(e) => e.stopPropagation()}>
        <div className="s3ad-grab" />
        <div className="s3ad-sh">
          <h3>{mode === 'add' ? 'عنوان جديد' : 'تعديل العنوان'}</h3>
          <button className="s3ad-x" onClick={onClose} aria-label="إغلاق">✕</button>
        </div>

        <span className="s3ad-lbl">نوع العنوان</span>
        <div className="s3ad-kinds">
          {KINDS.map((k) => (
            <button key={k} className={'s3ad-kind' + (row.label === k ? ' on' : '')} onClick={() => patch({ label: k })}>{k}</button>
          ))}
        </div>

        <span className="s3ad-lbl">المنطقة / القرية</span>
        <input className="s3ad-inp" list="s3ad-areas" value={row.area} onChange={(e) => patch({ area: e.target.value })} placeholder={'مثال: ' + (areas[0] || 'وسط البلد')} />
        <datalist id="s3ad-areas">{areas.map((a) => <option key={a} value={a} />)}</datalist>

        <span className="s3ad-lbl">الشارع ورقم المنزل</span>
        <input className="s3ad-inp" value={row.street} onChange={(e) => patch({ street: e.target.value })} placeholder="اسم الشارع أو أقرب وصف" />

        <span className="s3ad-lbl">الدور / الشقة</span>
        <input className="s3ad-inp" value={row.unit} onChange={(e) => patch({ unit: e.target.value })} placeholder="عمارة ١٢، الدور ٣، شقة ٤" />

        <span className="s3ad-lbl">علامة مميزة</span>
        <input className="s3ad-inp" value={row.landmark} onChange={(e) => patch({ landmark: e.target.value })} placeholder="جنب مسجد / مدرسة / محل معروف" />

        <div className="s3ad-maprow">
          <button className="s3ad-mapbtn" onClick={() => setShowMap((v) => !v)}><MapPin size={15} /> حدد مكانك على الخريطة</button>
          <button className="s3ad-gps" onClick={locate} disabled={gps} aria-label="تحديد موقعي"><Crosshair size={16} />{gps ? '…' : 'GPS'}</button>
        </div>
        {showMap ? <div className="s3ad-map"><SareeMapPick lat={row.lat} lng={row.lng} height={160} onPick={(lat, lng) => patch({ lat, lng })} hint="اضغط على الخريطة أو اسحب الدبوس" /></div> : null}
        <div className="s3ad-coords">{row.lat !== null && row.lng !== null ? 'الإحداثيات: ' + row.lat.toFixed(5) + ' , ' + row.lng.toFixed(5) : 'لسه محددتش مكانك على الخريطة'}</div>

        <label className="s3ad-togg">
          <span>خليه العنوان الافتراضي</span>
          <button type="button" className={'s3ad-sw' + (row.def ? ' on' : '')} onClick={() => patch({ def: !row.def })} aria-pressed={row.def}><i /></button>
        </label>

        <button className="s3ad-save" disabled={saving} onClick={() => onSave(row)}>{saving ? 'بنجهز العنوان…' : 'حفظ العنوان'}</button>
      </div>
    </div>
  );
}
'''

STYLES = r'''/* 354: شاشة «عناويني» للعميل — لستة كروت + شيت إضافة/تعديل */
.s3ad-screen{position:fixed;inset:0;z-index:940;background:#F5F7FA;color:#031D33;display:flex;flex-direction:column;padding-top:env(safe-area-inset-top,0px);overflow:hidden}
.s3ad-head{flex:none;display:flex;align-items:center;gap:10px;height:58px;padding:0 12px;background:#fff;border-bottom:1px solid #E3E9EF;position:sticky;top:0;z-index:2}
.s3ad-head h1{font-size:18px;font-weight:900;margin:0;color:#031D33}
.s3ad-back,.s3ad-acc{width:36px;height:36px;border-radius:11px;background:#F2F5F8;color:#0B4F86;display:grid;place-items:center;border:0}
.s3ad-acc{margin-inline-start:auto;color:#5B6B7C}
.s3ad-body{flex:1;overflow-y:auto;padding:12px 14px calc(28px + env(safe-area-inset-bottom,0px));-webkit-overflow-scrolling:touch}
.s3ad-topline{display:flex;align-items:center;gap:8px;margin:2px 0 4px}
.s3ad-cnt{font-size:11.5px;font-weight:800;color:#84909D}
.s3ad-sub{font-size:11.5px;font-weight:700;color:#84909D;margin:0 0 4px;line-height:1.7}
.s3ad-card{background:#fff;border:1px solid #E3E9EF;border-radius:16px;padding:12px 13px;margin-top:11px;box-shadow:0 1px 2px rgba(3,29,51,.04)}
.s3ad-card.def{border-color:#F6D3B6;box-shadow:0 8px 20px rgba(239,136,67,.10)}
.s3ad-top{display:flex;align-items:center;gap:9px}
.s3ad-ico{width:34px;height:34px;border-radius:11px;background:#FDF1E8;color:#B4531F;display:grid;place-items:center;flex:none}
.s3ad-ico.blue{background:#EAF2FA;color:#0B4F86}
.s3ad-ico.gray{background:#EEF2F6;color:#5B6B7C}
.s3ad-name{min-width:0;flex:1}
.s3ad-name b{display:block;font-size:14px;font-weight:900;color:#031D33}
.s3ad-name small{display:block;font-size:10.5px;font-weight:700;color:#84909D;margin-top:1px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.s3ad-badge{flex:none;font-size:10px;font-weight:900;padding:4px 9px;border-radius:20px;background:#FDECE1;color:#B4531F;display:inline-flex;align-items:center;gap:4px}
.s3ad-mkdef{flex:none;font-size:10px;font-weight:900;padding:5px 9px;border-radius:20px;background:#F2F5F8;color:#5B6B7C;border:0}
.s3ad-addr{margin-top:9px;background:#F5F7FA;border:1px solid #E3E9EF;border-radius:11px;padding:8px 10px;font-size:11.5px;line-height:1.8;color:#5B6B7C;font-weight:600}
.s3ad-addr b{color:#031D33;font-weight:800;display:block;font-size:12px}
.s3ad-act{display:flex;gap:8px;margin-top:10px}
.s3ad-btn{flex:1;height:40px;border-radius:11px;background:#fff;border:1.5px solid #E3E9EF;color:#5B6B7C;font-size:12px;font-weight:900;display:flex;align-items:center;justify-content:center;gap:6px}
.s3ad-btn.del{color:#C62828;border-color:#F6D5D5}
.s3ad-add{width:100%;margin-top:14px;height:50px;border-radius:14px;border:1.5px dashed #EF8843;background:#FFF7F1;color:#B4531F;font-size:13px;font-weight:900;display:flex;align-items:center;justify-content:center;gap:8px}
.s3ad-note{color:#84909D;font-size:9.5px;font-weight:700;text-align:center;margin-top:10px;line-height:1.7}
.s3ad-loading{font-size:12px;font-weight:800;color:#84909D;text-align:center;padding:26px 0}
.s3ad-empty{background:#fff;border:1px solid #E3E9EF;border-radius:16px;padding:22px 16px;margin-top:11px;text-align:center;display:flex;flex-direction:column;align-items:center;gap:6px;color:#84909D}
.s3ad-empty b{font-size:14px;font-weight:900;color:#031D33}
.s3ad-empty small{font-size:11px;font-weight:700;line-height:1.7}
.s3ad-login{margin-top:8px;height:42px;padding:0 22px;border-radius:12px;background:#EF8843;color:#fff;font-size:12.5px;font-weight:900;border:0}
.s3ad-ovl{position:fixed;inset:0;z-index:960;background:rgba(4,42,74,.38);display:flex;align-items:flex-end}
.s3ad-sheet{background:#fff;width:100%;max-height:92vh;overflow-y:auto;border-radius:22px 22px 0 0;padding:8px 14px calc(16px + env(safe-area-inset-bottom,0px));box-shadow:0 -10px 30px rgba(4,42,74,.18)}
.s3ad-grab{width:44px;height:4px;border-radius:3px;background:#DFE6EE;margin:0 auto 10px}
.s3ad-sh{display:flex;align-items:center;margin-bottom:6px}
.s3ad-sh h3{font-size:15px;font-weight:900;margin:0;color:#031D33}
.s3ad-x{margin-inline-start:auto;background:#F2F5F8;color:#5B6B7C;width:28px;height:28px;border-radius:9px;display:grid;place-items:center;font-size:12px;font-weight:900;border:0}
.s3ad-lbl{font-size:10.5px;font-weight:900;color:#5B6B7C;margin:10px 0 6px;display:block}
.s3ad-kinds{display:flex;gap:7px}
.s3ad-kind{flex:1;height:40px;border-radius:11px;border:1.5px solid #E3E9EF;background:#fff;color:#5B6B7C;font-size:11.5px;font-weight:900}
.s3ad-kind.on{border-color:#EF8843;background:#FFF7F1;color:#B4531F}
.s3ad-inp{width:100%;height:44px;border-radius:12px;border:1.5px solid #E3E9EF;background:#fff;color:#031D33;font-size:12.5px;font-weight:700;padding:0 12px;box-sizing:border-box}
.s3ad-inp::placeholder{color:#9AA6B2;font-weight:600}
.s3ad-maprow{display:flex;gap:8px;margin:12px 0 6px}
.s3ad-mapbtn{flex:1;height:42px;border-radius:11px;border:1.5px solid #E3E9EF;background:#fff;color:#0B4F86;font-size:11.5px;font-weight:900;display:flex;align-items:center;justify-content:center;gap:7px}
.s3ad-gps{width:74px;height:42px;border-radius:11px;border:1.5px solid #E3E9EF;background:#fff;color:#0B4F86;font-size:11px;font-weight:900;display:flex;align-items:center;justify-content:center;gap:5px}
.s3ad-map{border-radius:12px;overflow:hidden;border:1px solid #E3E9EF}
.s3ad-coords{font-size:10px;font-weight:700;color:#84909D;margin-top:6px;direction:ltr;text-align:end}
.s3ad-togg{display:flex;align-items:center;gap:8px;font-size:12px;font-weight:800;color:#031D33;margin:14px 0 4px}
.s3ad-sw{margin-inline-start:auto;width:46px;height:27px;border-radius:20px;background:#DFE6EE;display:flex;align-items:center;justify-content:flex-start;padding:0 3px;border:0;transition:background .15s}
.s3ad-sw.on{background:#EF8843;justify-content:flex-end}
.s3ad-sw i{width:21px;height:21px;border-radius:50%;background:#fff;display:block;box-shadow:0 1px 3px rgba(3,29,51,.2)}
.s3ad-save{width:100%;height:48px;border-radius:13px;background:#EF8843;color:#fff;font-size:13.5px;font-weight:900;margin-top:14px;border:0;box-shadow:0 8px 16px rgba(239,136,67,.28)}
.dark .s3ad-screen,.dark .s3ad-body{background:#0B1B29;color:#F5F7FA}
.dark .s3ad-head{background:#0F2436;border-bottom-color:#1E3A50}
.dark .s3ad-head h1{color:#F5F7FA}
.dark .s3ad-back{background:#17324A;color:#9CC7EE}
.dark .s3ad-card{background:#0F2436;border-color:#1E3A50}
.dark .s3ad-card.def{border-color:#8A4E22}
.dark .s3ad-name b,.dark .s3ad-addr b{color:#F5F7FA}
.dark .s3ad-addr{background:#132C41;border-color:#1E3A50;color:#B7C6D3}
.dark .s3ad-btn{background:#132C41;border-color:#1E3A50;color:#B7C6D3}
.dark .s3ad-sheet{background:#0F2436}
.dark .s3ad-sh h3,.dark .s3ad-togg{color:#F5F7FA}
.dark .s3ad-inp{background:#132C41;border-color:#1E3A50;color:#F5F7FA}
.dark .s3ad-kind{background:#132C41;border-color:#1E3A50;color:#B7C6D3}
.dark .s3ad-mapbtn,.dark .s3ad-gps{background:#132C41;border-color:#1E3A50;color:#9CC7EE}
.dark .s3ad-empty{background:#0F2436;border-color:#1E3A50}
.dark .s3ad-empty b{color:#F5F7FA}
'''

COMP.write_text(COMPONENT, encoding='utf-8')

anchor = "import { SareeRxRequest, nearestVerifiedPharmacy, type RxShortage } from './SareeRxRequest';"
if anchor not in s:
    raise SystemExit('import anchor not found')
s = s.replace(anchor, anchor + "\nimport SareeAddresses from './SareeAddresses';", 1)

row_old = "<button className=\"saree-menu-row\" onClick={()=>setModal('profile-address')}><span className=\"saree-menu-ico\"><MapPin size={18}/></span><b>عناويني</b>"
row_new = "<button className=\"saree-menu-row\" onClick={()=>setModal('addresses')}><span className=\"saree-menu-ico\"><MapPin size={18}/></span><b>عناويني</b>"
if row_old not in s:
    raise SystemExit('menu row anchor not found')
s = s.replace(row_old, row_new, 1)

render_anchor = "{modal==='profile-address'&&"
if render_anchor not in s:
    raise SystemExit('modal render anchor not found')
render = ("{modal==='addresses'&&<SareeAddresses onClose={()=>setModal('')} onProfile={()=>setModal('profile-address')} "
          "onLogin={()=>setModal('login')} notify={notify} signedIn={Boolean(currentUserId)}/>}\n ")
s = s.replace(render_anchor, render + render_anchor, 1)
APP.write_text(s, encoding='utf-8')

css = CSS.read_text(encoding='utf-8')
if 's3ad-screen' not in css:
    CSS.write_text(css.rstrip('\n') + '\n\n' + STYLES, encoding='utf-8')
print('addresses 355: applied')
