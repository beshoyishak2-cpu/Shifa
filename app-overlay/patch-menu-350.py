#!/usr/bin/env python3
"""Sari3 patch: menu export for the merchant, menu import for the admin.

  * merchant «المنتجات والمخزون» gets «تصدير المنيو CSV» (name, price, unit,
    section, description, availability — UTF-8 with BOM so Excel reads Arabic),
  * the admin «إدارة المنتجات» tab gets «استيراد أصناف من ملف»: pick the store,
    pick a CSV/TSV, see a preview with per-row errors, then import.
Idempotent.
"""
import pathlib
import sys

APP = pathlib.Path.cwd() / "src" / "App.tsx"
PANEL = pathlib.Path.cwd() / "src" / "SareeOperationsPanel.tsx"

EXPORT_FN_ANCHOR = "const restoreServerProduct=async(p:Product)=>{"
EXPORT_FN = (
    "const exportMenuCsv=()=>{const rows:string[][]=[['الاسم','السعر','الوحدة','القسم','الوصف','متاح']];"
    "products.filter(p=>merchantIds.includes(p.storeId)).forEach(p=>rows.push([p.name,String(p.price),p.unit||'',"
    "p.category||'',p.description||'',p.available?'نعم':'لا']));"
    "const csv='\\ufeff'+rows.map(r=>r.map(c=>'\"'+String(c).replace(/\"/g,'\"\"')+'\"').join(',')).join('\\r\\n');"
    "const blob=new Blob([csv],{type:'text/csv;charset=utf-8'});const a=document.createElement('a');"
    "const _d=new Date();const _p=(n:number)=>String(n).padStart(2,'0');a.href=URL.createObjectURL(blob);a.download='menu-'+_d.getFullYear()+'-'+_p(_d.getMonth()+1)+'-'+_p(_d.getDate())+'.csv';"
    "a.click();window.setTimeout(()=>URL.revokeObjectURL(a.href),2000);"
    "notify('تم تصدير المنيو ('+(rows.length-1)+' صنف)');};\n"
)

EXPORT_BTN_ANCHOR = "<h1>المنتجات والمخزون</h1>"
EXPORT_BTN = ("<div className=\"panel-head\" style={{marginBottom:6}}><span className=\"muted\">تصدير المنيو يطلع ملف CSV بيفتح في إكسل</span>"
              "<button type=\"button\" className=\"outline\" onClick={()=>exportMenuCsv()}>تصدير المنيو CSV</button></div>")

IMPORT_STATE_ANCHOR = "const say = (s: string) => setMessage(arText(s));"
IMPORT_STATE = """
  const [impMerchant, setImpMerchant] = useState('');
  const [impRows, setImpRows] = useState<{ name: string; price: number; unit: string; description: string }[]>([]);
  const [impErrs, setImpErrs] = useState<string[]>([]);
  const [impBusy, setImpBusy] = useState(false);
  const parseMenuFile = (text: string) => {
    const lines = text.replace(/\\r/g, '').split('\\n').filter(l => l.trim().length);
    if (!lines.length) { setImpRows([]); setImpErrs(['الملف فاضي']); return; }
    const tabs = (lines[0].match(/\\t/g) || []).length;
    const commas = (lines[0].match(/,/g) || []).length;
    const delim = tabs >= commas ? '\\t' : ',';
    const rows: { name: string; price: number; unit: string; description: string }[] = [];
    const errs: string[] = [];
    lines.forEach((line, i) => {
      const c = line.split(delim).map(x => x.trim().replace(/^"|"$/g, '').replace(/""/g, '"'));
      if (i === 0 && !isFinite(Number(String(c[1] || '').replace(/[^\\d.]/g, '')))) return;
      const name = String(c[0] || '').trim();
      const price = Number(String(c[1] || '').replace(/[^\\d.]/g, ''));
      if (!name) { errs.push('صف ' + (i + 1) + ': الاسم فاضي'); return; }
      if (!isFinite(price) || price <= 0) { errs.push('صف ' + (i + 1) + ': السعر غلط (' + (c[1] || 'فاضي') + ')'); return; }
      rows.push({ name, price, unit: String(c[2] || 'قطعة').slice(0, 20), description: String(c[4] || '').slice(0, 200) });
    });
    setImpRows(rows); setImpErrs(errs);
  };
  const commitImport = async () => {
    if (!db) return;
    if (!impMerchant) { say('اختار المتجر الأول'); return; }
    if (!impRows.length) { say('مفيش صفوف جاهزة للاستيراد'); return; }
    setImpBusy(true);
    try {
      const payload = impRows.map(r => ({ merchant_id: impMerchant, name: r.name, price: r.price, unit: r.unit, description: r.description || null, is_available: true }));
      const { error } = await db.from('products').insert(payload);
      if (error) throw error;
      const n = payload.length;
      setImpRows([]); setImpErrs([]); say('تم استيراد ' + n + ' صنف.');
      await load();
    } finally { setImpBusy(false); }
  };
"""

IMPORT_UI_ANCHOR = "{searchBox('products','ابحث باسم المنتج أو المتجر…')}"
IMPORT_UI = (
    "<div style={styles.card}><b>استيراد أصناف من ملف</b>"
    "<span style={{fontSize:12,color:P.sub}}>CSV أو TSV بالأعمدة: الاسم، السعر، الوحدة، القسم، الوصف — السطر الأول ممكن يكون عناوين.</span>"
    "<select value={impMerchant} onChange={e=>setImpMerchant(e.target.value)} style={styles.input}>"
    "<option value=\"\">— اختار المتجر —</option>"
    "{adminMerchants.map(m=><option key={m.id} value={m.id}>{m.name}</option>)}</select>"
    "<input type=\"file\" accept=\".csv,.tsv,.txt,text/csv\" style={styles.input} "
    "onChange={async e=>{const f=e.target.files?.[0]; if(!f)return; const t=await f.text(); parseMenuFile(t);}}/>"
    "{(impRows.length>0||impErrs.length>0)&&<div style={{display:'grid',gap:6}}>"
    "<span style={{fontSize:12}}>جاهز: {impRows.length} صنف · أخطاء: {impErrs.length}</span>"
    "{impErrs.slice(0,5).map((er,i)=><span key={i} style={{fontSize:11,color:'#b3261e'}}>{er}</span>)}"
    "<button style={{...styles.button,background:'#EF8843',color:'#fff'}} disabled={impBusy||!impRows.length||!impMerchant} "
    "onClick={()=>void commitImport()}>{impBusy?'بيحفظ…':'استورد '+impRows.length+' صنف'}</button></div>}"
    "</div>"
)


def main() -> int:
    if not APP.is_file() or not PANEL.is_file():
        print("run this from the repository root (src files not found)")
        return 2

    app = APP.read_text(encoding="utf-8")
    changed_app = False
    if "exportMenuCsv" not in app:
        i = app.find(EXPORT_FN_ANCHOR)
        if i < 0:
            print("anchor not found: restoreServerProduct")
            return 1
        app = app[:i] + EXPORT_FN + app[i:]
        changed_app = True
        print("export function added")
    if EXPORT_BTN_ANCHOR in app and "exportMenuCsv()" not in app.split(EXPORT_BTN_ANCHOR)[1][:400]:
        app = app.replace(EXPORT_BTN_ANCHOR, EXPORT_BTN_ANCHOR + EXPORT_BTN, 1)
        changed_app = True
        print("export button added")
    if changed_app:
        APP.write_text(app, encoding="utf-8")

    panel = PANEL.read_text(encoding="utf-8")
    changed = False
    if "parseMenuFile" not in panel:
        i = panel.find(IMPORT_STATE_ANCHOR)
        if i < 0:
            print("anchor not found: say()")
            return 1
        i += len(IMPORT_STATE_ANCHOR)
        panel = panel[:i] + IMPORT_STATE + panel[i:]
        changed = True
        print("import state added")
    if IMPORT_UI_ANCHOR in panel and "commitImport()" not in panel.split(IMPORT_UI_ANCHOR)[0][-1500:]:
        panel = panel.replace(IMPORT_UI_ANCHOR, IMPORT_UI + IMPORT_UI_ANCHOR, 1)
        changed = True
        print("import ui added")
    if changed:
        PANEL.write_text(panel, encoding="utf-8")

    print("menu import/export patch: done")
    return 0


if __name__ == "__main__":
    sys.exit(main())
