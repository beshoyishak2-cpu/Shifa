#!/usr/bin/env python3
"""Sari3 365: شاشة تأكيد الطلب ما تطلبش «الشارع» لو «العنوان بالظبط» مكتوب.

المشكلة: placeOrder كان بيشترط address.street من العنوان المحفوظ، رغم إن خانة
«العنوان بالظبط» (exactAddr) بقت مطلوبة ومتحققة وبتتبعت للسيرفر كـ p_exact_address.
فأي عميل عنده عنوان فيه القرية والـGPS بس من غير شارع كان الطلب بيقف وتفتح شاشة
العنوان بدل ما يكمّل.

اللي بيتغير (حاجتين في الكود + سطر الاختبار اللي بيثبت النص القديم):
1) جارد العنوان: الشارع أو العنوان بالظبط يكفي، وشاشة العنوان متتفتحش غير لو
   الاتنين فاضيين.
2) شيل جارد isUuid(address.id) — الكود بعديه بيحفظ العنوان بـ UUID جديد وبيبعت
   نفس الـid للسيرفر، فالجارد كان حاجز زيادة.

مفيش أي تغيير تاني. الباتش بيتطبق مرة واحدة ولو اتشغل تاني مش بيعمل حاجة.
"""
from pathlib import Path
import sys

APP = Path("src/App.tsx")
TEST = Path("tests/source-smoke.test.cjs")
if not APP.is_file():
    print("ERROR: src/App.tsx مش موجود — شغّل الباتش من جذر المشروع")
    sys.exit(1)

src = APP.read_text(encoding="utf-8")
changed = []

OLD_GUARD = (
    "if(!cart.length||!(backendReady?address.street.trim():String(address.area||'').trim())"
    "||!customer.name.trim()||!customer.phone.trim()){notify('أكمل الاسم ورقم الهاتف والعنوان قبل تأكيد الطلب');"
    "if(backendReady&&!address.street.trim())window.dispatchEvent(new Event('saree3:open-address'));return;}"
)
NEW_GUARD = (
    "if(!cart.length||!(backendReady?(address.street.trim()||exactAddr.trim()):String(address.area||'').trim())"
    "||!customer.name.trim()||!customer.phone.trim()){notify('أكمل الاسم ورقم الهاتف والعنوان قبل تأكيد الطلب');"
    "if(backendReady&&!address.street.trim()&&!exactAddr.trim())window.dispatchEvent(new Event('saree3:open-address'));return;}"
)
OLD_ID = (
    "if(!isUuid(address.id)){notify('احفظ عنوانك من زر العنوان بعد تسجيل الدخول قبل تأكيد الطلب');"
    "window.dispatchEvent(new Event('saree3:open-address'));return;}"
)

if NEW_GUARD in src:
    changed.append("guard: already applied")
elif OLD_GUARD in src:
    src = src.replace(OLD_GUARD, NEW_GUARD, 1)
    changed.append("guard: patched")
else:
    print("ERROR: مش لاقي جارد العنوان في placeOrder")
    sys.exit(1)

if OLD_ID in src:
    src = src.replace(OLD_ID, "", 1)
    changed.append("isUuid(address.id) guard: removed")
else:
    changed.append("isUuid(address.id) guard: already gone")

APP.write_text(src, encoding="utf-8")

if TEST.is_file():
    t = TEST.read_text(encoding="utf-8")
    OLD_T = 'assert.ok(app.includes("!(backendReady?address.street.trim():String(address.area||\'\').trim())"));'
    NEW_T = 'assert.ok(app.includes("!(backendReady?(address.street.trim()||exactAddr.trim()):String(address.area||\'\').trim())"));'
    if NEW_T in t:
        changed.append("source-smoke test: already updated")
    elif OLD_T in t:
        TEST.write_text(t.replace(OLD_T, NEW_T, 1), encoding="utf-8")
        changed.append("source-smoke test: updated")
    else:
        print("ERROR: مش لاقي سطر الاختبار القديم في source-smoke")
        sys.exit(1)

print("365: " + " | ".join(changed))
