import io
def rd(p): return io.open(p, encoding='utf-8').read()
def wr(p, s): io.open(p, 'w', encoding='utf-8').write(s)
def rep(s, old, new, n=1):
    assert s.count(old) == n, ('anchor', old[:70], s.count(old))
    return s.replace(old, new)

s = rd('src/App.tsx')
# ---- home sections from the database (falls back to the built-in 8 if the table is missing)
s = rep(s, "const leadLabel=", "const DEFAULT_TILES=[{id:'restaurant',key:'restaurant',label:'مطاعم',icon:'restaurant'},{id:'home_kitchen',key:'home_kitchen',label:'أكل بيتي',icon:'home_kitchen'},{id:'grocery',key:'grocery',label:'بقالة',icon:'grocery'},{id:'vegetables',key:'vegetables',label:'خضار',icon:'vegetables'},{id:'errand',key:'errand',label:'مشاوير',icon:'scooter'},{id:'cafe',key:'cafe',label:'كافيهات',icon:'cafe'},{id:'pharmacy',key:'pharmacy',label:'صيدليات',icon:'pharmacy'},{id:'doctors',key:'doctors',label:'الأطباء',icon:'doctor'}];\nconst leadLabel=")
s = rep(s, "const [adminPreview,setAdminPreview]=useState(false);", "const [adminPreview,setAdminPreview]=useState(false);const [homeSections,setHomeSections]=useState<any[]|null>(null);const [accountBlocked,setAccountBlocked]=useState('');")
s = rep(s, "const exitPreview=", "useEffect(()=>{if(!supabase)return;let live=true;const load=()=>{void supabase!.from('saree_home_sections').select('key,label,icon,service_type,sort_order,is_visible,is_custom').order('sort_order').then(({data,error}:any)=>{if(live&&!error&&data&&data.length)setHomeSections(data)})};load();window.addEventListener('saree3:sections-changed',load);return()=>{live=false;window.removeEventListener('saree3:sections-changed',load)};},[]);\n useEffect(()=>{if(!supabase||!currentUserId){setAccountBlocked('');return;}void supabase.from('saree_blocked_customers').select('reason').eq('user_id',currentUserId).maybeSingle().then(({data,error}:any)=>{setAccountBlocked(!error&&data?(data.reason||'تواصل مع الدعم'):'')});},[currentUserId]);\n const isClosed=(id:string)=>stores.find(x=>x.id===id)?.open===false;\n const exitPreview=")
a = s.index("{([{id:'restaurant',label:'مطاعم',icon:'restaurant'}")
b = s.index(" as {id:Service;label:string;icon:string}[])", a)
s = s[:a] + "{((homeSections&&homeSections.length?homeSections.filter((h:any)=>h.is_visible).map((h:any)=>({id:(h.service_type||h.key) as Service,key:h.key as string,label:h.label as string,icon:h.icon as string,custom:Boolean(h.is_custom)})):DEFAULT_TILES)" + s[b:].replace(" as {id:Service;label:string;icon:string}[])", " as {id:Service;key?:string;label:string;icon:string;custom?:boolean}[])", 1)
s = rep(s, "key={x.id} data-service={x.id}", "key={x.key||x.id} style={x.custom?{background:'#6FCB00',color:'#fff'}:undefined} data-service={x.id}")
# ---- open / closed everywhere
s = rep(s, "<span className=\"store-open\">{s.open?'مفتوح':'مغلق'}</span>", "<span className={'store-open '+(s.open?'is-open':'is-closed')}>{s.open?'مفتوح الآن':'مغلق الآن'}</span>", 2)
s = rep(s, "?.open?'مفتوح':'مغلق'}</small>", "?.open?'مفتوح الآن':'مغلق الآن'}</small>")
s = rep(s, "<div className=\"category-filters\"><button className={productCategory==='all'", "{isClosed(selectedStore||'')&&<div className=\"closed-banner\">🔒 هذا المتجر مغلق الآن ولا يستقبل طلبات</div>}<div className=\"category-filters\"><button className={productCategory==='all'")
s = rep(s, "<button className=\"add\" disabled={optionLoading} onClick={()=>void beginAddProduct(p)}><Plus size={16}/> أضف</button>", "<button className=\"add\" disabled={optionLoading||isClosed(p.storeId)} onClick={()=>void beginAddProduct(p)}>{isClosed(p.storeId)?'مغلق':<><Plus size={16}/> أضف</>}</button>", 2)
s = rep(s, "const beginAddProduct=async(p:Product)=>{", "const beginAddProduct=async(p:Product)=>{if(isClosed(p.storeId)){notify('المتجر مغلق الآن');return;}")
s = rep(s, "</header>{!backendReady&&", "</header>{accountBlocked&&<div className=\"blocked-strip\">⛔ حسابك موقوف. {accountBlocked}</div>}{!backendReady&&")
s = rep(s, "<span>{money(s.fee)} توصيل</span>{s.type==='home_kitchen'&&", "<span>{money(s.fee)} توصيل</span><span className={s.open?'oc-open':'oc-closed'}>{s.open?'● مفتوح الآن':'● مغلق الآن'}</span>{s.type==='home_kitchen'&&", 2)
wr('src/App.tsx', s)

p = rd('src/SareeOperationsPanel.tsx')
p = rep(p, "  const [adminOrders, setAdminOrders] = useState<Row[]>([]);", "  const [adminOrders, setAdminOrders] = useState<Row[]>([]);\n  const [sections, setSections] = useState<Row[]>([]);\n  const [blockedRows, setBlockedRows] = useState<Row[]>([]);\n  const [cancelRows, setCancelRows] = useState<Row[]>([]);\n  const [extrasReady, setExtrasReady] = useState(false);\n  useEffect(() => { if (role === 'admin' && open) void loadExtras(); }, [role, open, tab]);")
funcs = """  async function loadExtras() {
    if (!db) return;
    const [s, b, c] = await Promise.all([db.from('saree_home_sections').select('*').order('sort_order'), db.from('saree_blocked_customers').select('user_id,reason'), db.from('saree_order_cancellations').select('order_id,kind,reason')]);
    if (!s.error) setSections(s.data || []); if (!b.error) setBlockedRows(b.data || []); if (!c.error) setCancelRows(c.data || []);
    setExtrasReady(!s.error && !b.error && !c.error);
  }
  async function patchSection(key: string, patch: Row) {
    if (!db) return; const { error } = await db.from('saree_home_sections').update(patch).eq('key', key);
    if (error) throw error; await loadExtras(); window.dispatchEvent(new Event('saree3:sections-changed')); say('تم الحفظ.');
  }
  async function saveSectionLabel(key: string) {
    const el = document.getElementById('sl-' + key) as HTMLInputElement | null; const v = (el?.value || '').trim();
    if (!v) { say('اكتب اسم القسم.'); return; } await patchSection(key, { label: v });
  }
  async function moveSection(i: number, dir: number) {
    const a = sections[i], b = sections[i + dir]; if (!db || !a || !b) return;
    const r1 = await db.from('saree_home_sections').update({ sort_order: b.sort_order }).eq('key', a.key);
    const r2 = await db.from('saree_home_sections').update({ sort_order: a.sort_order }).eq('key', b.key);
    if (r1.error || r2.error) throw (r1.error || r2.error); await loadExtras(); window.dispatchEvent(new Event('saree3:sections-changed'));
  }
  async function addSection() {
    if (!db) return; const label = ((document.getElementById('ns-label') as HTMLInputElement | null)?.value || '').trim(); const type = (document.getElementById('ns-type') as HTMLSelectElement | null)?.value || 'restaurant';
    if (!label) { say('اكتب اسم القسم.'); return; }
    const next = sections.reduce((m, x) => Math.max(m, Number(x.sort_order) || 0), 0) + 1;
    const { error } = await db.from('saree_home_sections').insert({ key: 'c' + Date.now().toString(36), label, icon: 'bag', service_type: type, sort_order: next, is_visible: true, is_custom: true });
    if (error) throw error; await loadExtras(); window.dispatchEvent(new Event('saree3:sections-changed')); say('تمت إضافة القسم.');
  }
  async function deleteSection(key: string) {
    if (!db) return; const { error } = await db.from('saree_home_sections').delete().eq('key', key).eq('is_custom', true);
    if (error) throw error; await loadExtras(); window.dispatchEvent(new Event('saree3:sections-changed')); say('تم حذف القسم.');
  }
  async function setBlocked(id: string, on: boolean) {
    if (!db) return;
    if (on) {
      const uid = (await db.auth.getUser()).data.user?.id || null; const reason = ((document.getElementById('bk-' + id) as HTMLInputElement | null)?.value || '').trim() || null;
      const { error } = await db.from('saree_blocked_customers').upsert({ user_id: id, reason, blocked_by: uid }); if (error) throw error; say('تم حظر العميل.');
    } else {
      const { error } = await db.from('saree_blocked_customers').delete().eq('user_id', id); if (error) throw error; say('تم فك الحظر.');
    }
    await loadExtras();
  }
  async function cancelOrder(id: string) {
    if (!db) return; const kind = (document.getElementById('ck-' + id) as HTMLSelectElement | null)?.value || 'other'; const reason = (document.getElementById('cr-' + id) as HTMLInputElement | null)?.value || '';
    const { error } = await db.rpc('saree_admin_cancel_order', { p_order_id: id, p_kind: kind, p_reason: reason }); if (error) throw error;
    await load(); await loadExtras(); say('تم إلغاء الطلب وتسجيل السبب.');
  }
  async function setMerchantOpen(id: string, open: boolean) {
    if (!db) return; const { error } = await db.from('merchants').update({ is_open: open }).eq('id', id);
    if (error) throw error; await load(); say(open ? 'المتجر مفتوح الآن.' : 'المتجر مغلق الآن.');
  }
  async function setMerchantActive("""
p = rep(p, "  const [sections, setSections] = useState<Row[]>([]);", "  useEffect(() => { const h = () => setOpen(false); window.addEventListener('saree3:preview-customer', h); return () => window.removeEventListener('saree3:preview-customer', h); }, []);\n  const [sections, setSections] = useState<Row[]>([]);")
p = rep(p, "  async function setMerchantActive(", funcs)
p = rep(p, "{tile('⚙️', 'الإعدادات', 'settings')}", "{tile('⚙️', 'الإعدادات', 'settings')}{tile('🧩', 'أقسام الرئيسية', 'sections')}")
p = rep(p, "<span>الحالة: {m.is_active ? 'نشط' : 'متوقف'}{m.service_type", "<span>الحالة: {m.is_active ? 'نشط' : 'متوقف'} · {m.is_open ? 'مفتوح الآن' : 'مغلق الآن'}{m.service_type")
p = rep(p, "{btn(m.is_active ? 'إيقاف المتجر' : 'تفعيل المتجر', () => void run(() => setMerchantActive(m.id,!m.is_active)), !m.is_active)}</article>)}</>}", "{btn(m.is_active ? 'إيقاف المتجر' : 'تفعيل المتجر', () => void run(() => setMerchantActive(m.id,!m.is_active)), !m.is_active)}{btn(m.is_open ? 'إغلاق المتجر الآن' : 'فتح المتجر الآن', () => void run(() => setMerchantOpen(m.id,!m.is_open)), true)}</article>)}</>}")
cust = """<span>رصيد المحفظة: {money(adminWallets.find(w=>w.customer_id===c.id)?.balance || 0)}</span>{(() => { const n = adminOrders.filter(o => o.customer_id === c.id && o.status === 'cancelled' && ['no_answer','not_received'].includes(cancelRows.find(x => x.order_id === o.id)?.kind)).length; const bl = blockedRows.find(x => x.user_id === c.id); return <>{n > 0 && <span style={{ color: n >= 3 ? '#C62828' : '#8a6d00', fontWeight: 800 }}>طلبات ملغية (ماردش/ماستلمش): {n}{n >= 3 ? ' · ينفع تحظره' : ''}</span>}{bl ? <><span style={{ color: '#C62828', fontWeight: 800 }}>⛔ محظور{bl.reason ? ': ' + bl.reason : ''}</span>{btn('فك الحظر', () => void run(() => setBlocked(c.id, false)), true)}</> : <><input id={'bk-' + c.id} style={styles.input} placeholder="سبب الحظر (اختياري)"/>{btn('حظر العميل', () => void run(() => setBlocked(c.id, true)), true)}</>}</>; })()}</article>)}</>}"""
p = rep(p, "<span>رصيد المحفظة: {money(adminWallets.find(w=>w.customer_id===c.id)?.balance || 0)}</span></article>)}</>}", cust)
ordr = """{btn('حفظ حالة الطلب', () => {const el=document.getElementById('admin-order-'+o.id) as HTMLSelectElement;void run(()=>adminChangeOrderStatus(o.id,el.value));})}{o.status === 'cancelled' && cancelRows.find(x => x.order_id === o.id) && <span style={{ color: '#C62828' }}>سبب الإلغاء: {({no_answer:'العميل مردش',not_received:'العميل مستلمش',problem:'مشكلة',other:'أخرى'} as any)[cancelRows.find(x => x.order_id === o.id)!.kind]}{cancelRows.find(x => x.order_id === o.id)!.reason ? ' · ' + cancelRows.find(x => x.order_id === o.id)!.reason : ''}</span>}{!['delivered','cancelled'].includes(o.status) && <div style={{ display: 'grid', gap: 6, borderTop: '1px dashed #ddd', paddingTop: 8 }}><select id={'ck-' + o.id} style={styles.input}><option value="no_answer">العميل مردش</option><option value="not_received">العميل مستلمش الأوردر</option><option value="problem">مشكلة في الطلب</option><option value="other">سبب آخر</option></select><input id={'cr-' + o.id} style={styles.input} placeholder="ملاحظة (اختياري)"/>{btn('إلغاء الطلب بسبب', () => void run(() => cancelOrder(o.id)), true)}</div>}</article>)}</>}"""
p = rep(p, "{btn('حفظ حالة الطلب', () => {const el=document.getElementById('admin-order-'+o.id) as HTMLSelectElement;void run(()=>adminChangeOrderStatus(o.id,el.value));})}</article>)}</>}", ordr)
tab = """        {role === 'admin' && tab === 'sections' && <><b>أقسام الرئيسية</b><span style={styles.muted}>أظهر أو أخفِ كل قسم، رتّبه، وغيّر اسمه. القسم المضاف يعرض متاجر نوع واحد موجود.</span>{!extrasReady && <div style={styles.card}><span style={styles.muted}>لو الأقسام فاضية، شغّل سكربت SQL الخاص بالأقسام (باتش 321) في Supabase أولًا.</span></div>}{sections.map((sec, i) => <article style={styles.card} key={sec.key}><div style={{ display: 'flex', gap: 8, alignItems: 'center' }}><input id={'sl-' + sec.key} style={{ ...styles.input, flex: 1 }} defaultValue={sec.label}/>{btn('حفظ', () => void run(() => saveSectionLabel(sec.key)), true)}</div><div style={styles.row}>{btn(sec.is_visible ? 'إخفاء' : 'إظهار', () => void run(() => patchSection(sec.key, { is_visible: !sec.is_visible })), true)}{btn('↑', () => void run(() => moveSection(i, -1)), true)}{btn('↓', () => void run(() => moveSection(i, 1)), true)}{sec.is_custom && btn('حذف', () => void run(() => deleteSection(sec.key)), true)}</div></article>)}<section style={styles.card}><b>إضافة قسم جديد</b><input id="ns-label" style={styles.input} placeholder="اسم القسم"/><select id="ns-type" style={styles.input}>{[['restaurant','مطاعم'],['home_kitchen','أكل بيتي'],['grocery','بقالة'],['vegetables','خضار'],['cafe','كافيهات'],['pharmacy','صيدليات']].map(([v, l]) => <option key={v} value={v}>يعرض متاجر: {l}</option>)}</select>{btn('إضافة القسم', () => void run(addSection))}</section></>}
"""
k = "        {role === 'admin' && tab === 'customers' &&"
p = rep(p, k, tab + k)
wr('src/SareeOperationsPanel.tsx', p)

c = rd('src/style.css')
c += """
#root .store-open.is-open{background:#E8F7D0 !important;color:#3E7A00 !important}
#root .store-open.is-closed{background:#FDECEC !important;color:#C62828 !important}
#root .oc-open{color:#3E7A00;font-weight:800}
#root .oc-closed{color:#C62828;font-weight:800}
#root .closed-banner{background:#FDECEC;color:#C62828;font-weight:800;border-radius:14px;padding:10px 12px;margin:8px 0;text-align:center;font-size:13px}
#root .blocked-strip{background:#C62828;color:#fff;font-weight:800;text-align:center;padding:8px 12px;font-size:13px}
#root .product .add:disabled{background:#E5E7E0 !important;color:#7a8070 !important}
"""
wr('src/style.css', c)
print('patch-admin-control-321 applied ok')