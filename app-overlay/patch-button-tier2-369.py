#!/usr/bin/env python3
"""Second button tier: quieter orange buttons next to the main action.

Owner-approved 2026-12-25. The main button stays 56px / #EF8843 / pill /
Cairo 14px 900. A secondary action that sits next to it - cancel, back, reject,
secondary order actions - gets the same colour and pill shape but a lighter
weight (700) and a 44px height, so the eye still finds the main action first.

Touched: .ghost, .saree-btn.ghost, .s2-btn.ghost, .s3-reject, .s3mo-ghost,
.saree-cancel-trip.
Untouched: .outline (quiet third tier), small buttons, chips, icon buttons.
"""
import pathlib
import sys

MARK = "/* saree-main-button-tier2 */"

BLOCK = MARK + """
.ghost,.saree-btn.ghost,.s2-btn.ghost,.s3-reject,.s3mo-ghost,.saree-cancel-trip{background:#EF8843!important;color:#031D33!important;border:0!important;border-radius:999px!important;font-family:'Cairo',system-ui,sans-serif!important;font-size:14px!important;font-weight:700!important;padding:0 18px!important;height:44px!important;min-height:44px!important;box-shadow:none!important;display:inline-flex;align-items:center;justify-content:center;gap:6px}
"""


def main() -> int:
    target = pathlib.Path("src/style.css")
    if not target.exists():
        print("missing src/style.css", file=sys.stderr)
        return 1
    css = target.read_text(encoding="utf-8")
    if MARK in css:
        print("tier-2 style already applied")
        return 0
    target.write_text(css.rstrip() + "\n\n" + BLOCK, encoding="utf-8")
    print("tier-2 style appended to src/style.css")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
