#!/usr/bin/env python3
"""Build 407 - every number in the app is Latin 0-9.

The app already formats with 'ar-EG-u-nu-latn'; the only Arabic-Indic digits
left are 17 literal characters. They become Latin, and the merchant menu's
Arabic-Indic wrapper is removed so prices go back to the plain formatter."""
import pathlib, re, sys

ARABIC = '\u0660\u0661\u0662\u0663\u0664\u0665\u0666\u0667\u0668\u0669'
LATIN = '0123456789'
TRANS = str.maketrans(ARABIC, LATIN)

def main() -> int:
    total = 0
    for f in list(pathlib.Path('src').rglob('*.ts')) + list(pathlib.Path('src').rglob('*.tsx')):
        t = f.read_text(encoding='utf-8')
        orig = t
        # merchant menu: back to the plain formatter
        t = t.replace("{String(money(p.price)).split('').map(c=>/[0-9]/.test(c)?String.fromCharCode(0x0660+Number(c)):c).join('')}", "{money(p.price)}")
        t = t.replace("{s3money(p.price)}", "{money(p.price)}")
        t = t.replace("{s3ar(money(p.price))}", "{money(p.price)}")
        t = t.replace("{s3ar(sareePlural(items.length))}", "{sareePlural(items.length)}")
        t = t.replace("{s3ar(sareePlural(__loose.length))}", "{sareePlural(__loose.length)}")
        t = t.replace("{s3ar(sareePlural(products.filter(p=>merchantIds.includes(p.storeId)).length))}", "{sareePlural(products.filter(p=>merchantIds.includes(p.storeId)).length)}")
        t = t.replace("const s3ar=(v:string)=>String(v).replace(/[0-9]/g,d=>'" + ARABIC + "'[Number(d)]);\n", "")
        t = t.replace("const s3money=(n:number)=>new Intl.NumberFormat('ar-EG',{maximumFractionDigits:0}).format(Number(n)||0)+' ج.م';\n", "")
        # any literal Arabic-Indic digit anywhere becomes Latin
        n = sum(1 for ch in t if ch in ARABIC)
        t = t.translate(TRANS)
        if t != orig:
            f.write_text(t, encoding='utf-8')
            total += n
            print(f'{n:3d} {f}')
    print('arabic-indic digits converted:', total)
    return 0

sys.exit(main())
