#!/usr/bin/env python3
"""438: بالِت الألوان المرجعي + إصلاح عيوب الشريط السفلي الأربعة + خط رسم لوحة الإدارة في الليلي.

1. الألوان: نفس خريطة التقرير (تقرير الألوان — بناء 437) بالحرف:
   - كل قاعدة CSS بتتاخد بخريطة الوضع بتاعها: قواعد الليلي (.dark في السلكتور) بخريطة الليلي،
     والباقي بخريطة النهاري. الاستبدال مرة واحدة لكل درجة (مفيش سلسلة).
   - نفس الخريطة النهارية بتتطبق على الهيكسات اللي جوه style المباشر في الـTSX.
2. عيوب الشريط:
   - أيقونة العنصر النشط في شريط المندوب: كانت برتقالي على برتقالي -> كحلي على الدايرة البرتقالية.
   - الدايرة النشطة كانت مرفوعة 6px فوق النص -> ترجع مكانها.
   - مفتاح «متاح»: كان بيرسم مقبضين (:after + i) -> المقبض القديم (i) بيتشال، ويفضل مقبض واحد.
   - شرايط «المهام والتوصيلات»: مسافة سفلية للبانل بتاع مهام المندوب عشان الشريط ما يغطيهاش.
3. خط رسم «الطلبات — آخر 7 أيام» في الليلي: كان #0F172A على كارت غامق -> بيتقرأ من متغير،
   وفي الليلي بيبقى برتقالي الهوية.
مفيش تغيير في التخطيط ولا الترتيب ولا المحتوى ولا المنطق.
"""
from __future__ import annotations

import re
from pathlib import Path

MARK = "s3-theme-438"
CSS = Path("src/style.css")
SRC = Path("src")

LIGHT = {'#0b3357': '#0f172a', '#0a2550': '#0f172a', '#000000': '#0f172a', '#1e5aa8': '#0f172a', '#7b8799': '#5b6b7c', '#94a3b8': '#5b6b7c', '#c2cbd4': '#5b6b7c', '#c7d6e4': '#5b6b7c', '#c7d0d9': '#5b6b7c', '#f1f5f9': '#f1f4f8', '#f1f4f7': '#f1f4f8', '#fafbfc': '#f8fafc', '#f5f7fa': '#f8fafc', '#eaf2fa': '#f1f4f8', '#eaf1fb': '#f1f4f8', '#e7eef4': '#f1f4f8', '#d7e0e8': '#e3e9ef', '#fff3e6': '#fff4ec', '#fcece1': '#fff4ec', '#f9d4bb': '#ffe1d1', '#ffe7d2': '#ffe1d1', '#c62828': '#d24a43', '#b3261e': '#d24a43', '#c0392b': '#d24a43', '#b4432b': '#d24a43', '#a6482a': '#d24a43', '#1e7a3c': '#10b981', '#0b5c2c': '#10b981', '#e8f5ec': '#eaf7f0', '#a44a00': '#8a4b12', '#8a5410': '#8a4b12'}
DARK = {'#0a2550': '#131b2e', '#0f3f63': '#131b2e', '#12293c': '#131b2e', '#12212e': '#131b2e', '#131c31': '#131b2e', '#0e2233': '#131b2e', '#0b2e4a': '#131b2e', '#12395a': '#131b2e', '#12314f': '#131b2e', '#d7e0e8': '#243049', '#3a2412': '#2a1b12', '#ffe7d2': '#2a1b12', '#fff3e6': '#2a1b12', '#fcece1': '#2a1b12', '#f9d4bb': '#2a1b12', '#e8f5ec': '#0e2a1c', '#eaf7f0': '#0e2a1c', '#7b8799': '#8fa3b4', '#94a3b8': '#8fa3b4', '#c2cbd4': '#a9bcd6', '#c7d6e4': '#a9bcd6', '#c7d0d9': '#a9bcd6', '#0b3357': '#a9bcd6', '#1e5aa8': '#a9bcd6', '#000000': '#f8fafc', '#c62828': '#ff8a80', '#b3261e': '#ff8a80', '#c0392b': '#ff8a80', '#b4432b': '#ff8a80', '#a6482a': '#ff8a80', '#1e7a3c': '#10b981', '#0b5c2c': '#10b981', '#a44a00': '#ffc9a8', '#8a4b12': '#ffc9a8', '#8a5410': '#ffc9a8'}

BLOCK = """

/* s3-theme-438: عيوب الشريط السفلي */
.app .mobile-bottom-nav button.active svg{margin:0!important}
.mobile-bottom-nav.s3-role-driver button.active svg{stroke:#0f172a!important}
.s3-role-driver .saree-switch i{display:none!important}
.s3-role-driver section.panel:has(.s3-order-chips){padding-bottom:calc(96px + env(safe-area-inset-bottom,0px))}
/* s3-theme-438: خط رسم لوحة الإدارة في الليلي */
.app.dark .s3ah-line{--s3ah-line:#FF5A1F;--s3ah-fill:#FF5A1F}
"""

HEX = re.compile(r"#[0-9a-fA-F]{6}")


def rewrite(text: str, table: dict) -> str:
    return HEX.sub(lambda m: table.get(m.group(0).lower(), m.group(0)), text)


def walk(css: str, table: dict) -> str:
    out, pos = [], 0
    while True:
        ob = css.find("{", pos)
        if ob == -1:
            out.append(rewrite(css[pos:], table))
            break
        sel = css[pos:ob]
        depth, j = 0, ob
        while j < len(css):
            if css[j] == "{":
                depth += 1
            elif css[j] == "}":
                depth -= 1
                if depth == 0:
                    break
            j += 1
        body = css[ob + 1:j]
        s = sel.strip()
        if s.startswith("@media") or s.startswith("@supports") or s.startswith("@layer"):
            out.append(sel + "{" + walk(body, table) + "}")
        else:
            t = DARK if ".dark" in s else table
            out.append(rewrite(sel, table) + "{" + rewrite(body, t) + "}")
        pos = j + 1
    return "".join(out)


def main() -> None:
    css = CSS.read_text(encoding="utf-8")
    if MARK in css:
        print("438: style.css already patched")
    else:
        before = css
        css = walk(css, LIGHT)
        n = sum(1 for a, b in zip(before, css) if a != b)
        CSS.write_text(css + BLOCK, encoding="utf-8")
        print("438: css rewritten, chars changed", n)

    changed = []
    for f in sorted(SRC.rglob("*.tsx")):
        t = f.read_text(encoding="utf-8")
        nt = rewrite(t, LIGHT)
        if nt != t:
            f.write_text(nt, encoding="utf-8")
            changed.append(f.name)
    print("438: tsx rewritten", changed)

    adm = SRC / "SareeAdminHome.tsx"
    if adm.exists():
        t = adm.read_text(encoding="utf-8")
        if "s3ah-line-438" in t:
            print("438: chart already patched")
        else:
            o = t
            t = t.replace('<stop offset="0" stopColor="#0F172A" stopOpacity=".16" />',
                          '<stop offset="0" style={{ stopColor: "var(--s3ah-fill,#0F172A)" }} stopOpacity=".16" />')
            t = t.replace('<stop offset="1" stopColor="#0F172A" stopOpacity="0" />',
                          '<stop offset="1" style={{ stopColor: "var(--s3ah-fill,#0F172A)" }} stopOpacity="0" />')
            t = t.replace('<path d={line} fill="none" stroke="#0F172A"',
                          '<path d={line} fill="none" className="s3ah-line-438" style={{ stroke: "var(--s3ah-line,#0F172A)" }} stroke="#0F172A"')
            if t == o:
                raise SystemExit("438: chart path not found")
            adm.write_text(t, encoding="utf-8")
            print("438: chart line now reads --s3ah-line")
    print("438: done")


if __name__ == "__main__":
    main()
