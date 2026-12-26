#!/usr/bin/env python3
"""Build 405 - merchant menu polish from review: Arabic-Indic digits, dark-mode
chip and switch, brighter pencil in dark, and the CSV row back to one line."""
import pathlib, sys

APP = pathlib.Path('src/App.tsx')
CSS = pathlib.Path('src/style.css')

BLOCK_START = "{role==='merchant'&&tab==='inventory'&&"
BLOCK_END = '<details className="s3mm-adv">'

CSV_OLD = '<div className="panel-head" style={{marginBottom:6}}><span className="muted">تصدير المنيو يطلع ملف CSV بيفتح في إكسل</span><button type="button" className="outline" onClick={()=>exportMenuCsv()}>تصدير المنيو CSV</button></div>'
CSV_NEW = '<div className="s3mm-csv"><button type="button" className="outline" onClick={()=>exportMenuCsv()}>تصدير المنيو CSV</button><small>يفتح في إكسل</small></div>'

CSSBLOCK = """
/* ===== build 405: merchant menu polish ===== */
.s3mm-csv{display:flex;align-items:center;justify-content:space-between;gap:10px;margin:2px 0 12px}
.s3mm-csv small{font-size:11px;color:var(--muted)}
.s3mm-count{background:rgba(169,188,214,.22)!important;color:var(--muted)!important;border-radius:999px!important;padding:3px 9px!important;font-size:11px!important;white-space:nowrap}
#root .app.dark .s3mm-count{background:rgba(169,188,214,.18)!important;color:#C7D6E4!important}
.s3mm-ico{color:var(--muted)!important;font-size:15px!important}
#root .app.dark .s3mm-ico{color:#C7D6E4!important;border-color:rgba(169,188,214,.30)!important;background:rgba(169,188,214,.10)!important}
.s3mm-ico.del{color:#D24A43!important;border-color:rgba(210,74,67,.45)!important}
#root .app.dark .s3mm-ico.del{color:#FF9A93!important;border-color:rgba(255,154,147,.45)!important;background:rgba(210,74,67,.14)!important}
.s3mm-sw{width:46px!important;height:26px!important;min-width:46px!important;border-radius:999px!important;background:#CBD5E1!important;border:0!important;position:relative!important;flex:none!important;padding:0!important;display:inline-block!important}
.s3mm-sw i{position:absolute!important;top:3px!important;left:3px!important;width:20px!important;height:20px!important;border-radius:50%!important;background:#fff!important;box-shadow:0 1px 3px rgba(3,12,30,.35)!important;transition:left .16s!important}
.s3mm-sw.on{background:#0A2550!important}
.s3mm-sw.on i{left:23px!important;background:#fff!important}
#root .app.dark .s3mm-sw{background:#2A4370!important}
#root .app.dark .s3mm-sw.on{background:#FF7B1C!important}
#root .app.dark .s3mm-sw.on i{background:#0A2550!important}
/* ===== end build 405 ===== */
"""

def main() -> int:
    s = APP.read_text(encoding='utf-8')
    i = s.find(BLOCK_START); j = s.find(BLOCK_END, i)
    if i == -1 or j == -1:
        print('block not found'); return 1
    blk = s[i:j]
    if 's3mm-csv' in blk:
        print('already applied'); return 0
    n_price = blk.count('<SareePrice id={p.id} price={p.price}/>')
    blk = blk.replace('<SareePrice id={p.id} price={p.price}/>', '{sareeDigits(money(p.price))}')
    if CSV_OLD not in blk:
        print('csv row not found'); return 1
    blk = blk.replace(CSV_OLD, CSV_NEW, 1)
    s = s[:i] + blk + s[j:]
    APP.write_text(s, encoding='utf-8')
    css = CSS.read_text(encoding='utf-8')
    st = css.find('/* ===== build 405')
    en = css.find('/* ===== end build 405 ===== */')
    if st != -1:
        css = css[:st] + (css[en+len('/* ===== end build 405 ===== */'):] if en != -1 else '')
    CSS.write_text(css.rstrip('\n') + '\n' + CSSBLOCK, encoding='utf-8')
    print(f'polish applied; prices converted: {n_price}')
    return 0

sys.exit(main())
