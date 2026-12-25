#!/usr/bin/env python3
"""Main button labels: drop the "·" separator before the amount.

Owner-approved 2026-12-25: buttons read "تأكيد الطلب · ١٢٠ ج.م" and
"أضف للسلة · ١٠٠ ج.م". The middot read like a stray zero at small sizes, so the
label and the amount are separated by a plain space instead. The amount itself
stays on both buttons.
"""
import pathlib
import sys

RESTORE = ("<>{payment==='المحفظة الإلكترونية'?'تأكيد الطلب بالمحفظة':'تأكيد الطلب'}</>}",
           "<>{payment==='المحفظة الإلكترونية'?'تأكيد الطلب بالمحفظة':'تأكيد الطلب'} {money(total)}</>}")
CHECKOUT = ("<>{payment==='المحفظة الإلكترونية'?'تأكيد الطلب بالمحفظة':'تأكيد الطلب'} · {money(total)}</>}",
            "<>{payment==='المحفظة الإلكترونية'?'تأكيد الطلب بالمحفظة':'تأكيد الطلب'} {money(total)}</>}")
ADD = ("أضف للسلة · {money(optionSheetUnit*optionQty)}",
       "أضف للسلة {money(optionSheetUnit*optionQty)}")


def main() -> int:
    target = pathlib.Path("src/App.tsx")
    if not target.exists():
        print("missing src/App.tsx", file=sys.stderr)
        return 1
    src = target.read_text(encoding="utf-8")
    changed = []
    if RESTORE[0] in src:
        src = src.replace(RESTORE[0], RESTORE[1], 1)
        changed.append("restored amount on checkout button")
    if CHECKOUT[0] in src:
        src = src.replace(CHECKOUT[0], CHECKOUT[1], 1)
        changed.append("checkout button separator removed")
    if ADD[0] in src:
        src = src.replace(ADD[0], ADD[1], 1)
        changed.append("add-to-cart button separator removed")
    if not changed:
        print("button labels already clean")
        return 0
    target.write_text(src, encoding="utf-8")
    print("; ".join(changed))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
