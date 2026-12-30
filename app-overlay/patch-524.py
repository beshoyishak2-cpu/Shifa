#!/usr/bin/env python3
# 524: «أقسام الرئيسية» في الأدمن — الاختيار التلاتي (متاح / قريباً / مخفي)
# بدل زرار «اقفلها» بس. الحالة النشطة برتقالي #FF5A1F بنص أبيض.
# الإخفاء بيقرا عمود is_hidden الجديد (سكريبت 202612300003)، والرئيسية بتفلتره.
# مفيش أي تغيير في الترتيب ولا في الأسماء ولا حذف بيانات.
import pathlib
import sys

OPS = pathlib.Path('src/SareeOperationsPanel.tsx')
s = OPS.read_text(encoding='utf-8')

start_mark = "{role === 'admin' && tab === 'sections' && <>"
end_mark = "{role === 'admin' && tab === 'customers'"

new_block = """{role === 'admin' && tab === 'sections' && <><b>أقسام الرئيسية</b><span style={styles.muted}>«متاح» = العميل بيفتحها عادي. «قريباً» = الأيقونة ظاهرة ومكتوب عليها «قريباً» ومش بتفتح. «مخفي» = مش ظاهرة في الرئيسية خالص. رتّب الأقسام وغيّر أسماءها من هنا كمان.</span>{!extrasReady && <div style={styles.card}><span style={styles.muted}>لو الأقسام فاضية، جرّب تحديث الصفحة بعد شوية. لو لسه فاضية كلّم الدعم.</span></div>}{sections.map((sec, i) => { const secState = sec.is_hidden ? 'hid' : (sec.is_visible ? 'on' : 'soon'); return <article style={styles.card} key={sec.key} id={'ops-section-' + sec.key} tabIndex={-1}><div style={{ display: 'flex', gap: 8, alignItems: 'center' }}><input id={'sl-' + sec.key} style={{ ...styles.input, flex: 1 }} defaultValue={sec.label}/>{btn('حفظ', () => void run(() => saveSectionLabel(sec.key)), true)}</div><div style={{ display: 'flex', gap: 6, marginTop: 8 }} role="group" aria-label={'حالة قسم ' + sec.label}>{([['on', 'متاح'], ['soon', 'قريباً'], ['hid', 'مخفي']] as const).map(([k, l]) => { const on = secState === k; return <button key={k} type="button" aria-pressed={on} disabled={busy} onClick={() => void run(() => patchSection(sec.key, k === 'on' ? { is_visible: true, is_hidden: false } : k === 'soon' ? { is_visible: false, is_hidden: false } : { is_visible: false, is_hidden: true }))} style={{ flex: 1, minHeight: 40, border: 0, borderRadius: 12, font: 'inherit', fontSize: 12.5, fontWeight: 800, cursor: 'pointer', background: on ? '#FF5A1F' : P.chip, color: on ? '#fff' : P.chipTx, boxShadow: on ? '0 6px 14px rgba(255,90,31,.22)' : 'none' }}>{l}</button>; })}</div><div style={styles.row}>{btn('↑', () => void run(() => moveSection(i, -1)), true)}{btn('↓', () => void run(() => moveSection(i, 1)), true)}{sec.is_custom && btn('حذف', () => void run(() => deleteSection(sec.key)), true)}</div></article>; })}<section style={styles.card}><b>إضافة قسم جديد</b><input id="ns-label" style={styles.input} placeholder="اسم القسم"/><select id="ns-type" style={styles.input}>{[['restaurant', 'مطاعم'], ['home_kitchen', 'أكل بيتي'], ['grocery', 'بقالة'], ['vegetables', 'خضار'], ['cafe', 'كافيهات'], ['pharmacy', 'صيدليات']].map(([v, l]) => <option key={v} value={v}>يعرض متاجر: {l}</option>)}</select>{btn('إضافة القسم', () => void run(addSection))}</section></>}
        """

i = s.find(start_mark)
j = s.find(end_mark, i + 1) if i >= 0 else -1
if i < 0 or j < 0:
    sys.exit('patch-524: admin sections block anchors missing')
if 'is_hidden' not in s[i:j]:
    s = s[:i] + new_block + s[j:]
else:
    print('patch-524: sections block already updated')

old_err = """    if (!db) return; const { error } = await db.from('saree_home_sections').update(patch).eq('key', key);
    if (error) throw error; await loadExtras();"""
new_err = """    if (!db) return; const { error } = await db.from('saree_home_sections').update(patch).eq('key', key);
    if (error) { const em = String(error.message || ''); if (em.indexOf('is_hidden') >= 0) throw new Error('عمود الإخفاء لسه ما اتشغّلش على قاعدة البيانات. شغّل سكريبت 202612300003 الأول وبعدها جرّب تاني.'); throw error; }
    await loadExtras();"""
if old_err in s and 'عمود الإخفاء لسه' not in s:
    s = s.replace(old_err, new_err, 1)

OPS.write_text(s, encoding='utf-8')

APP = pathlib.Path('src/App.tsx')
a = APP.read_text(encoding='utf-8')
pairs = [
    ("select('key,label,icon,service_type,sort_order,is_visible,is_custom')",
     "select('key,label,icon,service_type,sort_order,is_visible,is_custom,is_hidden')"),
    ("closed:!h.is_visible}))", "closed:!h.is_visible,hidden:Boolean(h.is_hidden)}))"),
    (".filter(x=>x.id!=='doctors'||doctorsLive)", ".filter(x=>x.id!=='doctors'||doctorsLive).filter((x:any)=>!x.hidden)"),
]
for old, new in pairs:
    if new in a:
        continue
    if old not in a:
        sys.exit(f'patch-524: app anchor missing: {old[:40]}')
    a = a.replace(old, new, 1)
APP.write_text(a, encoding='utf-8')
print('patch-524: admin sections 3-state control + home hides hidden sections')

# build trigger 2026-12-30
