#!/usr/bin/env python3
"""patch-490: تطبيق العميل يقرا مفاتيح طرق الدفع من saree_app_settings.

قبل كده الشيك أوت كان بيقرا customer_instapay_enabled / customer_wallet_enabled من
saree_app_config، وشاشة الإدارة «طرق الدفع» بتكتب instapay_enabled / mobile_wallet_enabled
في saree_app_settings — فالمفتاح مكنش واصل للعميل.

بعد التغيير: الكاش بيفضل زي ما هو، والمحفظة/إنستا باي بياخدوا قيمتهم من saree_app_settings.
لو قراءة الإعدادات فشلت (أو رجعت فاضية) بنرجع لقيم saree_app_config زي الأول — مفيش قفل ومفيش تعطيل للشيك أوت.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APP = ROOT / 'src' / 'App.tsx'
app = APP.read_text(encoding='utf-8')

old = "setCashOn(onOf('customer_cash_enabled',true));setWalletOn(onOf('customer_wallet_enabled',false));setInstaOn(onOf('customer_instapay_enabled',false));"
assert app.count(old) == 1, 'checkout payment flags anchor'

new = ("let cashFlag=onOf('customer_cash_enabled',true);let walletFlag=onOf('customer_wallet_enabled',false);let instaFlag=onOf('customer_instapay_enabled',false);"
       "/* patch-490: مفاتيح طرق الدفع من إعدادات الإدارة (saree_app_settings) */"
       "try{const{data:s1}=await sb.from('saree_app_settings').select('mobile_wallet_enabled,instapay_enabled').eq('id',true).maybeSingle();"
       "const r1:any=Array.isArray(s1)?s1[0]:s1;"
       "if(r1){const truthy=(v:any)=>{const t=String(v==null?'':v).toLowerCase();return v===true||t==='true'||t==='1'||t==='on'||t==='yes'};"
       "walletFlag=truthy(r1.mobile_wallet_enabled);instaFlag=truthy(r1.instapay_enabled);}}"
       "catch{/* فشلت القراءة — نرجع لقيم saree_app_config زي ما هي */}"
       "if(!alive)return;"
       "setCashOn(cashFlag);setWalletOn(walletFlag);setInstaOn(instaFlag);")

app = app.replace(old, new, 1)
APP.write_text(app, encoding='utf-8')
print('patch-490 applied (customer checkout reads payment switches from saree_app_settings)')
