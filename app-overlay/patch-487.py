#!/usr/bin/env python3
"""patch-487: ملاحظة مراجعة الإيصال تظهر للإدارة في سجل الإيصالات.

- الدالة العامة بقت بتخزن الملاحظة في review_note (وnote) — SQL في supabase/migrations.
- هنا الشاشة بس: بنقرا review_note مع سجل الإيصالات ونعرضه تحت سطر المراجعة.
- مفيش أي تغيير في التصميم أو التخطيط؛ سطر نصي بنفس ستايل الأسطر الجانبية الموجودة.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PANEL = ROOT / 'src' / 'SareeOperationsPanel.tsx'

src = PANEL.read_text(encoding='utf-8')

old_select = "select('id,order_id,amount,payment_method,storage_path,status,created_at,reviewed_at,orders(status,updated_at,total)')"
new_select = "select('id,order_id,amount,payment_method,storage_path,status,created_at,reviewed_at,review_note,note,orders(status,updated_at,total)')"

if old_select in src:
    assert src.count(old_select) == 1, 'history select anchor'
    src = src.replace(old_select, new_select, 1)
else:
    assert new_select in src, 'history select already changed unexpectedly'

old_span = ("<span style={styles.muted}>\u0627\u0644\u0637\u0644\u0628: {r.order_id} \u00b7 "
            "\u0627\u0644\u0645\u0631\u0627\u062c\u0639\u0629: {r.reviewed_at ? new Date(r.reviewed_at).toLocaleString('ar-EG-u-nu-latn') : '\u063a\u064a\u0631 \u0645\u062a\u0627\u062d'}</span>")
note_line = ("<span style={styles.muted}>\u0645\u0644\u0627\u062d\u0638\u0629 \u0627\u0644\u0625\u062f\u0627\u0631\u0629: "
             "{String(r.review_note || r.note || '')}</span>")

if note_line not in src:
    assert src.count(old_span) == 1, 'history span anchor'
    src = src.replace(old_span, old_span + "{(r.review_note || r.note) && " + note_line + "}", 1)

PANEL.write_text(src, encoding='utf-8')
print('patch-487 applied (receipt review note shown in the admin receipts history)')
