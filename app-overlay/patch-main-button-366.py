#!/usr/bin/env python3
"""One main-button style across the app.

Owner-approved 2026-12-25: every primary action button (customer, merchant,
driver, admin) uses the same shape as the product screen button - pill
(border-radius 999), brand orange #EF8843, ink text #031D33, Cairo 14px/900,
15px padding - so a single line of text gives 56px height.

Small controls stay as they are: .primary.small, chips, +/- steppers, tab
icons, icon buttons, .outline / .ghost secondary buttons.
"""
import pathlib
import sys

MARK = "/* saree-main-button-unified */"

BLOCK = MARK + """
.primary:not(.small),.primary.full,.saree-add-btn,.s3-save,.s3-gps,.s3-trip-confirm,.s3-accept,.s3-go,.cap-main,.saree-cartbar-btn,.saree-login-submit,.saree-btn.lime,.s2-btn.lime{background:#EF8843!important;color:#031D33!important;border:0!important;border-radius:999px!important;font-family:'Cairo',system-ui,sans-serif!important;font-size:14px!important;font-weight:900!important;padding:15px!important;box-shadow:none!important;display:inline-flex;align-items:center;justify-content:center;gap:7px}
.primary.full,.s2-btn.lime{width:100%}
"""


def main() -> int:
    target = pathlib.Path("src/style.css")
    if not target.exists():
        print("missing src/style.css", file=sys.stderr)
        return 1
    css = target.read_text(encoding="utf-8")
    if MARK in css:
        print("main-button style already applied")
        return 0
    target.write_text(css.rstrip() + "\n\n" + BLOCK, encoding="utf-8")
    print("main-button style appended to src/style.css")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
