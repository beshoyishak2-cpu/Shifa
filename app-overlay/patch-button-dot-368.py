#!/usr/bin/env python3
"""Checkout confirm button: plain space before the amount, no middot.

Owner-approved 2026-12-25: the button read "تأكيد الطلب · ١٢٠ ج.م". At button
size the middot reads like a stray zero, so it is replaced by a single space:
"تأكيد الطلب ١٢٠ ج.م". The amount itself is unchanged - it is the same
sareePayable(...) value the invoice total row shows.
"""
import pathlib
import sys

OLD = "} · {money(sareePayable("
NEW = "} {money(sareePayable("


def main() -> int:
    target = pathlib.Path("src/App.tsx")
    if not target.exists():
        print("missing src/App.tsx", file=sys.stderr)
        return 1
    src = target.read_text(encoding="utf-8")
    if OLD in src:
        src = src.replace(OLD, NEW, 1)
        target.write_text(src, encoding="utf-8")
        print("checkout confirm button: middot removed")
        return 0
    if NEW in src:
        print("checkout confirm button already clean")
        return 0
    print("confirm button pattern not found", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
