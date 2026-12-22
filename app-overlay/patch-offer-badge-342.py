#!/usr/bin/env python3
"""Sari3 patch: offer badge on product cards (variant 1, approved 22 Dec 2026).

Adds a small orange «عرض» pill on the product photo for any product marked as an
offer, on every store and every merchant:
  * a live compare-at price above the selling price (a real discount), or
  * a live offer end date (offer_ends_at), with no discount needed.
The price line itself is never changed, so a product with no real discount keeps
its normal price. Runs after patch-launch-334-tap.py, so it sees the final
sources. Idempotent: running it twice changes nothing.
"""
import pathlib
import sys

ROOT = pathlib.Path.cwd()
APP = ROOT / "src" / "App.tsx"
CSS = ROOT / "src" / "style.css"

HELPER = (
    "const sareeOfferLive=(p:Product)=>{const ends=p.offerEnds?Date.parse(String(p.offerEnds)):NaN;"
    "if(!isNaN(ends)&&ends<=Date.now())return false;"
    "return (p.compareAt!=null&&Number(p.compareAt)>Number(p.price||0))||!isNaN(ends);};\n"
)
HELPER_ANCHOR = "const storeHasOffer="

FAV_OLD = 'aria-label="مفضلة" onClick={(e)=>{e.stopPropagation();toggleFavProduct(p.id)}}><Heart size={16}/></button>'
FAV_NEW = FAV_OLD + '{sareeOfferLive(p)&&<span className="saree-offer-pill">عرض</span>}'

CSS_BLOCK = """
/* patch-offer-badge-342: orange «عرض» pill on the product photo */
.product-art .saree-offer-pill{position:absolute;top:6px;right:6px;z-index:3;background:#EF8843;color:#fff;font-weight:800;font-size:11px;line-height:1;padding:5px 9px;border-radius:999px;box-shadow:0 2px 6px rgba(0,0,0,.25);pointer-events:none;letter-spacing:.2px}
"""


def main() -> int:
    if not APP.is_file() or not CSS.is_file():
        print("run this from the repository root (src/App.tsx and src/style.css not found)")
        return 2

    app = APP.read_text(encoding="utf-8")
    changed = False

    if "sareeOfferLive" not in app:
        i = app.find(HELPER_ANCHOR)
        if i < 0:
            print("anchor not found: storeHasOffer")
            return 1
        app = app[:i] + HELPER + app[i:]
        changed = True

    if "saree-offer-pill" not in app:
        n = app.count(FAV_OLD)
        if n == 0:
            print("anchor not found: product card favourite button")
            return 1
        app = app.replace(FAV_OLD, FAV_NEW)
        print("offer pill added to %d product card(s)" % n)
        changed = True

    if changed:
        APP.write_text(app, encoding="utf-8")

    css = CSS.read_text(encoding="utf-8")
    if "saree-offer-pill" not in css:
        CSS.write_text(css.rstrip("\n") + "\n" + CSS_BLOCK, encoding="utf-8")
        changed = True

    print("offer badge patch: %s" % ("applied" if changed else "already applied"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
