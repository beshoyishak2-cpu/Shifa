#!/usr/bin/env python3
"""540 — كارت «مستحق للمنصة» عند المندوب.

(١٣) الكارت كان بيقول «مستحق للمنصة · مفيش مشاوير مكتملة» بعد ما مشوار اتسلّم،
    لأن النص بيتبني على `due` بس. لما أجرة التوصيل تطلع صفر (توصيل مجاني أو رسوم
    المتجر صفر) المبلغ المستحق يبقى صفر والنص بيقول «مفيش مشاوير» رغم إن فيه
    مشاوير مكتملة. بقى النص بيفرّق بين «فيه مشاوير بس مفيش مستحقات» و«مفيش مشاوير».
"""

from pathlib import Path

P = Path('src') / 'SareeMoney.tsx'
text = P.read_text(encoding='utf-8')

old = "  const zero = Math.abs(Number(r.due) || 0) < 0.01;\n  const label = st === 'locked' ? '🔒 الحساب مقفول لحد ما تسجل التوريد' : r.due < 0 ? 'ليك عند المنصة' : zero ? (r.kind === 'courier' ? 'مستحق للمنصة · مفيش مشاوير مكتملة' : 'مستحق للمنصة · مفيش مبيعات مكتملة') : 'عليك';"
new = ("  const zero = Math.abs(Number(r.due) || 0) < 0.01;\n"
       "  // عدد المشاوير/الطلبات المكتملة جاي من السيرفر — من غيره الكارت كان بيقول «مفيش مشاوير»\n"
       "  // لما أجرة التوصيل تطلع صفر (توصيل مجاني) والمستحق يبقى صفر.\n"
       "  const doneCount = Number(r.count) || 0;\n"
       "  const zeroLabel = r.kind === 'courier'\n"
       "    ? (doneCount > 0 ? 'مستحق للمنصة · ' + doneCount + ' مشوار مكتمل ومفيش مبالغ مستحقة' : 'مستحق للمنصة · مفيش مشاوير مكتملة')\n"
       "    : (doneCount > 0 ? 'مستحق للمنصة · ' + doneCount + ' طلب مكتمل ومفيش مبالغ مستحقة' : 'مستحق للمنصة · مفيش مبيعات مكتملة');\n"
       "  const label = st === 'locked' ? '🔒 الحساب مقفول لحد ما تسجل التوريد' : r.due < 0 ? 'ليك عند المنصة' : zero ? zeroLabel : 'عليك';")

if text.count(old) != 1:
    raise SystemExit(f'patch-540: expected 1 match of the label line, found {text.count(old)}')
P.write_text(text.replace(old, new), encoding='utf-8')
print('patch-540: applied (13 the money card tells an empty due apart from no completed trips)')
