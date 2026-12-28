# -*- coding: utf-8 -*-
"""460: a hairline strip showed under the onboarding slides — the page background, not the slide.

Measured on 472 at 390x844: the slide ends at y=843 while the viewport is 844, so one CSS pixel
of the page background shows along the bottom edge (white in light mode). The slide also sits at
top:-1, so the same seam can open at the top. Fix: pin the slide to the full viewport and paint
the page navy while a slide is up, so no seam can show whatever the inset is.
"""
from pathlib import Path

BLOCK = r"""/* ===== 460: no seam under the onboarding slides ===== */
html:has(.s3-intro),body:has(.s3-intro){background:#0F172A!important}
#root:has(.s3-intro){background:#0F172A!important}
html body .s3-intro{top:0!important;height:100dvh!important;min-height:100dvh!important;margin-top:0!important;margin-bottom:0!important;padding-bottom:0!important}
html body .s3-intro-viewport{height:100%!important}
"""

ROOT = Path(__file__).resolve().parent.parent
CSS = ROOT / 'src' / 'style.css'

css = CSS.read_text(encoding='utf-8')
marker = '/* ===== 460:'
i = css.find(marker)
if i != -1:
    j = css.find('/* ===== ', i + len(marker))
    css = css[:i] + (css[j:] if j != -1 else '')
css = css.rstrip() + '\n' + BLOCK
CSS.write_text(css, encoding='utf-8')
print('460: onboarding slides pinned to the viewport, page painted navy under them')
