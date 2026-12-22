#!/usr/bin/env python3
"""Sari3 patch: tidy store card on phones.

The store card (used on the home list and inside the «مطاعم» page) carried a dark
round "←" badge and let its meta chips wrap into four rows at phone width. This
makes the card clean on phones: no stray arrow, name on one line, chips in a tidy
wrapping row. No data shown is added or removed. Desktop keeps the current look.
Idempotent: running it twice changes nothing.
"""
import pathlib
import sys

CSS = pathlib.Path.cwd() / "src" / "style.css"

BLOCK = """
/* patch-store-card-343: tidy store card on phones (no stray arrow, no chip pile-up) */
@media(max-width:650px){
  .store-card{gap:11px;padding:12px;align-items:flex-start}
  .store-card:after{display:none!important}
  .store-icon{width:56px;height:56px;border-radius:14px;flex:none;margin-top:1px}
  .store-main{flex:1 1 auto;min-width:0;gap:4px;align-items:stretch;text-align:right}
  .store-main b{font-size:14.5px;line-height:1.4;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
  .store-meta{display:flex;flex-wrap:wrap;gap:4px 8px;margin-top:4px;font-size:9.5px;line-height:1.6}
  .store-meta>span{flex:none;max-width:100%;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
  .store-meta .store-hours{font-size:9.5px}
  .store-meta .store-badge,.store-meta .saree-ad-tag{font-size:9px}
}
"""


def main() -> int:
    if not CSS.is_file():
        print("run this from the repository root (src/style.css not found)")
        return 2
    css = CSS.read_text(encoding="utf-8")
    if "patch-store-card-343" in css:
        print("store card patch: already applied")
        return 0
    CSS.write_text(css.rstrip("\n") + "\n" + BLOCK, encoding="utf-8")
    print("store card patch: applied")
    return 0


if __name__ == "__main__":
    sys.exit(main())
