#!/usr/bin/env python3
"""Sari3 patch: admin can archive, restore and finally delete a product.

Adds to the admin «إدارة المنتجات» tab:
  * «أرشفة» for a live product (sets archived_at, keeps the row and photo),
  * «استرجاع» for an archived one,
  * «حذف نهائي» (photo removed from storage, then the row) for an archived one.
The list shows archived products with a clear «مؤرشف» state. Idempotent.
"""
import pathlib
import sys

PANEL = pathlib.Path.cwd() / "src" / "SareeOperationsPanel.tsx"

SELECT_OLD = "db.from('products').select('id,name,price,is_available,merchant_id,created_at,badge,badge_starts_on,badge_ends_on')"
SELECT_NEW = "db.from('products').select('id,name,price,is_available,merchant_id,created_at,badge,badge_starts_on,badge_ends_on,archived_at,image_url')"

FN_ANCHOR = "say(available ? 'تم إظهار المنتج.' : 'تم إخفاء المنتج.');\n  }\n"

SET_ARCHIVED = """
  const setProductArchived = async (id: string, archived: boolean) => {
    if (!db) return;
    const { error } = await db.from('products').update({ archived_at: archived ? new Date().toISOString() : null, ...(archived ? { is_available: false } : {}) }).eq('id', id);
    if (error) throw error; await load(); say(archived ? 'تم أرشفة المنتج — بياناته وصورته محفوظين.' : 'تم استرجاع المنتج.');
  };
  const purgeProduct = async (id: string, imageUrl?: string | null) => {
    if (!db) return;
    try {
      const url = String(imageUrl || ''); const marker = '/product-images/'; const idx = url.indexOf(marker);
      if (idx >= 0) { const path = decodeURIComponent(url.slice(idx + marker.length).split('?')[0]); if (path) await db.storage.from('product-images').remove([path]); }
    } catch { /* الصورة مش موجودة أو الرابط مختلف — بنكمل الحذف */ }
    const { error } = await db.from('products').delete().eq('id', id);
    if (error) throw error; await load(); say('تم الحذف النهائي.');
  };
"""

CARD_OLD = "<span>الحالة: {p.is_available ? 'متاح' : 'مخفي'}</span>{btn(p.is_available ? 'إخفاء المنتج' : 'إظهار المنتج', () => void run(() => setProductAvailable(p.id,!p.is_available)), !p.is_available)}"
CARD_NEW = ("<span>الحالة: {(p as any).archived_at ? 'مؤرشف' : (p.is_available ? 'متاح' : 'مخفي')}</span>"
            "{(p as any).archived_at"
            "? <>{btn('استرجاع', () => void run(() => setProductArchived(p.id,false)), true)}"
            "{btn('حذف نهائي', () => { if (window.confirm('حذف \"'+p.name+'\" نهائيًا؟ الصورة هتتشال من التخزين والصنف مش هيرجع.')) void run(() => purgeProduct(p.id,(p as any).image_url)); }, true)}</>"
            ": <>{btn(p.is_available ? 'إخفاء المنتج' : 'إظهار المنتج', () => void run(() => setProductAvailable(p.id,!p.is_available)), !p.is_available)}"
            "{btn('أرشفة', () => { if (window.confirm('تأرشف \"'+p.name+'\"؟ هيختفي من المتجر وتقدر ترجّعه.')) void run(() => setProductArchived(p.id,true)); }, true)}</>}")


def main() -> int:
    if not PANEL.is_file():
        print("run this from the repository root (src/SareeOperationsPanel.tsx not found)")
        return 2
    src = PANEL.read_text(encoding="utf-8")
    changed = False

    if "const setProductArchived = async" not in src:
        if SELECT_OLD in src:
            src = src.replace(SELECT_OLD, SELECT_NEW, 1)
            changed = True
            print("select widened")
        if FN_ANCHOR not in src:
            print("anchor not found: setProductAvailable body")
            return 1
        i = src.find(FN_ANCHOR) + len(FN_ANCHOR)
        src = src[:i] + SET_ARCHIVED + src[i:]
        changed = True
        print("functions added")

    if CARD_OLD in src:
        src = src.replace(CARD_OLD, CARD_NEW, 1)
        changed = True
        print("card buttons added")
    elif "أرشفة" not in src:
        print("anchor not found: product card")
        return 1

    if changed:
        PANEL.write_text(src, encoding="utf-8")
    print("admin archive patch: done")
    return 0


if __name__ == "__main__":
    sys.exit(main())
