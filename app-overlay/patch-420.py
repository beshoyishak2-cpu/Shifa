#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
420 — خانات فورم الإعلان مابتفضيش بعض.

المشكلة: الفورم كان بيرجع من مسودة الجلسة (sessionStorage) كل ما الشاشة تتبني من جديد،
والـsnapshot القديم كان بيكتب فوق اللي المستخدم عمله للتو (اختيار متجر يمسح الصورة،
وصورة تمسح المتجر). الحل:
١) المسودة بقت في متغير على مستوى الموديول (بتفضل موجودة طول ما التطبيق شغال) + sessionStorage
   كنسخة احتياطية لإعادة تحميل الصفحة.
٢) الاسترجاع بيحصل مرة واحدة بس (ref guard)، وبيعبي الخانات الفاضية بس — مش بيكتب فوق أي حاجة.
٣) حفظ المسودة مابيمسحهاش على أول رندر (اللي كان بيمسحها قبل ما الاسترجاع يقراها).
٤) رابط الصورة بيتحفظ في المسودة لحظة نجاح الرفع، فلو الشاشة اتبنت تاني الصورة بتفضل.
   Idempotent.
"""
import pathlib, sys

ROOT = pathlib.Path('.')
ADS = ROOT / 'src' / 'SareeAds.tsx'
MARK = 's3-ad-draft-420'


def rd(p):
    return p.read_text(encoding='utf-8')


def wr(p, s):
    p.write_text(s, encoding='utf-8')


def sub(s, old, new, where, count=1):
    if old not in s:
        raise SystemExit('420: anchor missing in %s: %s' % (where, old[:70]))
    return s.replace(old, new, count)


s = rd(ADS)
if MARK in s:
    print('420: already applied')
    sys.exit(0)

# ١) مسودة على مستوى الموديول
s = sub(s, "const DRAFT_KEY = 'saree3:ad-draft';",
        "const DRAFT_KEY = 'saree3:ad-draft';\n"
        "/* %s: مسودة الفورم عايشة بره الكومبوننت — بتفضل موجودة لو الشاشة اتبنت من جديد */\n"
        "let AD_DRAFT: any = null;" % MARK,
        'ads/moduleDraft')

# ٢) الاسترجاع: مرة واحدة، والخانات الفاضية بس
old_restore = """  /* s3-ad-photo-419: استرجاع المسودة أول ما الشاشة تفتح */
  useEffect(() => {
    try {
      const raw = sessionStorage.getItem(DRAFT_KEY);
      if (!raw) return;
      const d = JSON.parse(raw);
      if (!d || typeof d !== 'object') return;
      setForm(f => ({ ...f, ...d, id: '' }));
      if (d.image_url) { setImgOk(true); setUploadState('ok'); }
    } catch { /* مسودة تالفة = بنبدأ من الأول */ }
  }, []);"""
new_restore = """  /* %s: استرجاع المسودة مرة واحدة، والخانات الفاضية بس — مفيش كتابة فوق اللي المستخدم عمله */
  useEffect(() => {
    if (restoredRef.current) return;
    restoredRef.current = true;
    try {
      let d: any = AD_DRAFT;
      if (!d) {
        const raw = sessionStorage.getItem(DRAFT_KEY);
        d = raw ? JSON.parse(raw) : null;
      }
      if (!d || typeof d !== 'object') return;
      AD_DRAFT = d;
      setForm(f => {
        const next: any = { ...f, id: '' };
        Object.keys(EMPTY).forEach((k) => {
          const cur = (f as any)[k];
          const val = d[k];
          if (val === undefined || val === null) return;
          /* الخانة بتتحسب فاضية لو لسه على القيمة الافتراضية (نص الزرار «اطلب الآن»، المبلغ 0) */
          const isEmpty = cur === '' || cur === null || cur === undefined || cur === (EMPTY as any)[k];
          if (isEmpty) next[k] = val;
        });
        return next;
      });
      if (d.image_url) { setImgOk(true); setUploadState('ok'); }
    } catch { /* مسودة تالفة = بنبدأ من الأول */ }
  }, []);""" % MARK
s = sub(s, old_restore, new_restore, 'ads/restore')

# ٣) حفظ المسودة: مش بنمسحها على أول رندر، وبنكتب في الموديول كمان
old_save = """  /* s3-ad-photo-419: حفظ المسودة مع أي تغيير */
  useEffect(() => {
    try {
      const empty = !form.merchant_id && !form.title && !form.subtitle && !form.image_url && !form.starts_at;
      if (empty) sessionStorage.removeItem(DRAFT_KEY);
      else sessionStorage.setItem(DRAFT_KEY, JSON.stringify({ ...form, id: '' }));
    } catch { /* */ }
  }, [form]);"""
new_save = """  /* %s: حفظ المسودة مع أي تغيير (ومن غير ما نمسحها على أول رندر) */
  useEffect(() => {
    if (!restoredRef.current) return;
    try {
      const empty = !form.merchant_id && !form.title && !form.subtitle && !form.image_url && !form.starts_at;
      AD_DRAFT = empty ? null : { ...form, id: '' };
      if (empty) sessionStorage.removeItem(DRAFT_KEY);
      else sessionStorage.setItem(DRAFT_KEY, JSON.stringify({ ...form, id: '' }));
    } catch { /* */ }
  }, [form]);""" % MARK
s = sub(s, old_save, new_save, 'ads/save')

# ٤) ref للاسترجاع
s = sub(s, "  const fileRef = useRef<HTMLInputElement | null>(null);",
        "  const fileRef = useRef<HTMLInputElement | null>(null);\n"
        "  const restoredRef = useRef(false); /* %s */" % MARK,
        'ads/ref')

# ٥) الصورة بتتحفظ في المسودة لحظة نجاح الرفع (قبل أي إعادة بناء)
s = sub(s, "      set('image_url', url);\n      setImgOk(true);\n      setUploadState('ok');",
        "      set('image_url', url);\n"
        "      /* %s: رابط الصورة يتكتب في المسودة على طول، فلو الشاشة اتبنت تاني الصورة بتفضل */\n"
        "      try { AD_DRAFT = { ...(AD_DRAFT || {}), image_url: url, merchant_id: form.merchant_id, title: form.title, subtitle: form.subtitle, cta_label: form.cta_label, placement: form.placement, city: form.city, starts_at: form.starts_at, ends_at: form.ends_at, amount_paid: form.amount_paid, is_active: form.is_active }; } catch { /* */ }\n"
        "      setImgOk(true);\n      setUploadState('ok');" % MARK,
        'ads/uploadDraft')

wr(ADS, s)
print('420: form fields no longer wipe each other (module draft + restore-once + merge into empty only)')
