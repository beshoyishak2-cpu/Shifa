#!/usr/bin/env python3
# 520: كارت «كود الخصم» الواحد في إتمام الطلب —
# بدل كارتين (كوبون المنصة + كوبون المتجر) كانوا تحت خالص بعد الملاحظات،
# بقى كارت محايد واحد فوق الإكرامية والملاحظات، وبيفتح كود المتجر وكود سريع مع بعض.
# الشكل والمكان بس: نفس دوال السيرفر ونفس الحساب، مفيش أي تغيير في الداتابيز.
import pathlib
import sys

p = pathlib.Path('src/App.tsx')
s = p.read_text(encoding='utf-8')

old_imp = "import SareeStoreCouponAdmin, { SareeStoreCouponBox, couponDiscount, type StoreCoupon } from './SareeStoreCoupon';"
new_imp = "import SareeStoreCouponAdmin, { SareeStoreCouponBox, SareeCouponCard, couponDiscount, type StoreCoupon } from './SareeStoreCoupon';"
if new_imp not in s:
    if old_imp not in s:
        sys.exit('patch-520: coupon import anchor missing')
    s = s.replace(old_imp, new_imp, 1)

card = "{backendReady&&payment==='الدفع عند الاستلام'&&<SareeCouponCard merchantId={cartStore} subtotal={subtotal} coupon={coupon} onCoupon={setCoupon} storeCoupon={storeCoupon} onStoreCoupon={setStoreCoupon}/>}"

old_boxes = ("{backendReady&&payment==='الدفع عند الاستلام'&&<CouponBox delivery={delivery} subtotal={subtotal} value={coupon} onChange={setCoupon}/>}"
             "{backendReady&&payment==='الدفع عند الاستلام'&&<SareeStoreCouponBox merchantId={cartStore} subtotal={subtotal} value={storeCoupon} onChange={setStoreCoupon}/>}")
if old_boxes in s:
    s = s.replace(old_boxes, '', 1)

if card not in s:
    anchor = '<textarea className="saree-item-notes saree-checkout-notes"'
    i = s.find(anchor)
    if i < 0:
        sys.exit('patch-520: checkout notes anchor missing')
    s = s[:i] + card + s[i:]

p.write_text(s, encoding='utf-8')
print('patch-520: single coupon card placed above tip and notes')
