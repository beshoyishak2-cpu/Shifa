#!/usr/bin/env python3
"""432: اختيار مكان الإعلان في فورم الأدمن — أربعة أماكن، لكل مكان مقاسه.

- قائمة «مكان الإعلان» أول حاجة في الفورم: بانر الرئيسية (hero) / أول القائمة (nearest) /
  صفحات الأقسام (section) / صفحة المتجر (store). الافتراضي بانر الرئيسية.
- تحت القائمة تلميح المقاس للمكان المختار.
- مكان «صفحة المتجر» بيظهر في صفحة المتجر المختار بس (الربط بالمتجر موجود أصلاً في الفورم).
"""
from __future__ import annotations

from pathlib import Path

SRC = Path("src/SareeAds.tsx")
MARK = "s3-ad-placement-432"

ANCHOR = """      <section className="panel form-panel">
        <h2>{form.id ? 'تعديل إعلان' : 'إعلان جديد'}</h2>

        {/* ١) الصورة */}"""

BLOCK = """      <section className="panel form-panel">
        <h2>{form.id ? 'تعديل إعلان' : 'إعلان جديد'}</h2>

        {/* s3-ad-placement-432: مكان الإعلان */}
        <label>مكان الإعلان
          <select value={form.placement} onChange={e => set('placement', e.target.value as any)}>
            <option value="hero">بانر الرئيسية</option>
            <option value="nearest">أول القائمة</option>
            <option value="section">صفحات الأقسام</option>
            <option value="store">صفحة المتجر</option>
          </select>
        </label>
        <small className="muted">
          {form.placement === 'hero'
            ? 'بانر الرئيسية: بيظهر في كاروسيل الرئيسية بس. المقاس 1.85:1 — مثال 1014×548 بكسل. سيب حوالي ٧٪ مسافة فاضية حوالين أي كلام جوه الصورة.'
            : form.placement === 'nearest'
              ? 'أول القائمة: مش بانر — المتجر المختار بيطلع أول واحد في «الأقرب إليك» وعليه شارة «إعلان». الصورة بتظهر في قائمة الإعلانات هنا بس، مش للعميل. المقاس المقترح 1.85:1 — مثال 1014×548.'
              : form.placement === 'section'
                ? 'صفحات الأقسام: بيظهر فوق قائمة المتاجر في صفحة القسم. المقاس المقترح ٢:١ — مثال ١٢٠٠×٦٠٠ بكسل. التطبيق بيعرض الصورة كاملة بنسبتها، فأي مقاس شغال.'
                : 'صفحة المتجر: بيظهر جوه صفحة المتجر المختار تحت بيانات المتجر، ومش بيظهر في أي متجر تاني. المقاس المقترح ٢:١ — مثال ١٢٠٠×٦٠٠ بكسل. التطبيق بيعرض الصورة كاملة بنسبتها.'}
        </small>
        {form.placement === 'store' && !form.merchant_id && (
          <small style={{ color: '#8A5300', fontWeight: 800 }}>اختار المتجر اللي تحت — الإعلان هيظهر في صفحته بس.</small>
        )}

        {/* ١) الصورة */}"""


OLD_HINT = """        <small className="muted">{form.placement === 'hero'
          ? 'دي صورة البانر الكامل. التطبيق بيعرضها على مقاس كارت الرئيسية بالظبط (1.68:1 زي 1200×714)، فلو نسبتك مختلفة الصورة بتتقص. سيب حوالي 7% مسافة فاضية حوالين أي كلام جوه الصورة.'
          : 'الصورة بتظهر جوه الإعلان في مكانه.'}</small>"""

NEW_HINT = """        <small className="muted">الصورة بتظهر كاملة بنسبتها الأصلية في أي مكان — مفيش قص.</small>"""


def main():
    src = SRC.read_text(encoding="utf-8")
    if MARK in src or "مكان الإعلان" in src:
        print("432: SareeAds.tsx already patched")
        return
    if ANCHOR not in src:
        raise SystemExit("432: form anchor missing in SareeAds.tsx")
    src = src.replace(ANCHOR, BLOCK, 1)
    if OLD_HINT in src:
        src = src.replace(OLD_HINT, NEW_HINT, 1)
        print("432: old hero-only size hint replaced (image is never cropped now)")
    SRC.write_text(src, encoding="utf-8")
    print("432: placement selector + per-place size hints added to the ad form")


if __name__ == "__main__":
    main()
