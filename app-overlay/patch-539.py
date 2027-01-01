#!/usr/bin/env python3
"""539 — إصلاحات دورة الطلب الكاملة على CRISPY.

(٩) كارت الطلب عند المتجر: الزرار الأساسي (ابدأ التجهيز / جاهز للاستلام / اطلب مندوب)
    كان خلفيته navy ولون نصه navy — يعني شريط أسود فاضي. النص بقى أبيض.
(١٢) شيت «صورة التسليم»: بقى فوق شريط التنقّل السفلي (كان الشريط بيبان من وراه)،
    وفيه زرار «رجوع» واضح تحت الصورة بدل ما الشيت يبقى فاضي.
(١٥) كارت الكابتن عند العميل: سطر «رقم اللوحة لسه مش مسجل» بيتشال بدل ما يعرض رسالة ناقصة.
(١٦) صورة التسليم: بتتعرض أكبر ومن غير الخلفية السوداء اللي كانت حوالين الصورة.
"""

from pathlib import Path

SRC = Path('src')
APP = SRC / 'App.tsx'
CSS = SRC / 'style.css'
PROOF = SRC / 'SareeProofPhoto.tsx'


def load(p):
    return p.read_text(encoding='utf-8')


def save(p, s):
    p.write_text(s, encoding='utf-8')


def rep(text, old, new, n=1, label=''):
    found = text.count(old)
    if found != n:
        raise SystemExit(f'patch-539 [{label}]: expected {n} match(es) of {old[:80]!r}, found {found}')
    return text.replace(old, new)


# ─────────────────── (١٥) سطر «رقم اللوحة لسه مش مسجل» ───────────────────
text = load(APP)
text = rep(
    text,
    "{!c.plate?<span>رقم اللوحة لسه مش مسجل</span>:null}",
    "",
    label='plate-line',
)
save(APP, text)

# ─────────────────── (١٢) شيت صورة التسليم فوق شريط التنقّل ───────────────────
text = load(PROOF)
text = rep(
    text,
    "<div className={'overlay saree-item-overlay saree-chat-root' + (darkNow() ? ' dark' : '')} dir=\"rtl\" onClick={onClose}>",
    "<div className={'saree-proof-overlay saree-chat-root' + (darkNow() ? ' dark' : '')} dir=\"rtl\" onClick={onClose}>",
    label='proof-overlay',
)
text = rep(
    text,
    "{url && !imgErr && <span className=\"saree-proof-hint\">{when ? 'اتصورت: ' + when : 'صورة التسليم على الطلب'}</span>}\n        </div>",
    "{url && !imgErr && <span className=\"saree-proof-hint\">{when ? 'اتصورت: ' + when : 'صورة التسليم على الطلب'}</span>}\n"
    "          <button type=\"button\" className=\"primary full saree-proof-back\" onClick={onClose}>رجوع</button>\n"
    "        </div>",
    label='proof-back',
)
save(PROOF, text)

# ─────────────────── (٩) لون نص الزرار navy + (١٢/١٦) ستايل الشيت ───────────────────
text = load(CSS)
text = text.rstrip('\n') + '\n' + '''
/* ===== patch-539 ===== */
/* (٩) الزرار الأساسي في كارت الطلب عند المتجر: الخلفية navy والنص كان navy كمان
   (شريط أسود فاضي في «ابدأ التجهيز» و«جاهز للاستلام» و«اطلب مندوب»). */
.s3mo-pri.navy{color:#fff!important}
.s3mo-pri.navy svg{color:#fff!important}
/* (١٢) شيت صورة التسليم: طبقة فوق شريط التنقّل السفلي + زرار رجوع واضح. */
.saree-proof-overlay{position:fixed!important;inset:0!important;z-index:2147483647!important;background:rgba(10,37,80,.55);display:flex!important;align-items:center!important;justify-content:center!important;padding:14px!important;direction:rtl}
.saree-proof-overlay>.saree-item-sheet{width:min(560px,100%)!important;max-height:88dvh!important;overflow:auto!important;margin:0!important}
.saree-proof-back{margin-top:10px!important}
/* (١٦) الصورة أكبر ومن غير خلفية سوداء حوالين الصورة. */
.saree-proof-overlay .saree-proof-shot{max-height:70vh!important;background:transparent!important;object-fit:contain!important}
'''
save(CSS, text)

print('patch-539: applied (9 merchant primary button text, 12 proof sheet above the dock + back, 15 plate line, 16 proof image)')
