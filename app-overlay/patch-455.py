# -*- coding: utf-8 -*-
"""455: white labels that outrank the ID-prefixed dark rules (intro slides, permission sheet,
location snack), and the login body on the app's own 22dp content line."""
from pathlib import Path

BLOCK = r"""/* ===== 455: white labels on the first-open flow and the login on the app's 22dp line ===== */
html #root .s3-intro.is-photo .s3-intro-cta,html #root .s3-intro.is-photo .s3-intro-next,
html #root .s3-intro .s3-intro-cta,html #root .s3-intro .s3-intro-next,
html body .s3-intro-cta,html body .s3-intro-next{color:#fff!important}
html #root .s3-notif-ask .s3-notif-ask-yes,html body .s3-notif-ask-yes{color:#fff!important}
html body .s3-geo-snack-go{color:#fff!important}
html body .overlay.s3auth-overlay .s3auth-body{padding-left:22px!important;padding-right:22px!important}
"""

ROOT = Path(__file__).resolve().parent.parent
CSS = ROOT / 'src' / 'style.css'

css = CSS.read_text(encoding='utf-8')
marker = '/* ===== 455:'
i = css.find(marker)
if i != -1:
    j = css.find('/* ===== ', i + len(marker))
    css = css[:i] + (css[j:] if j != -1 else '')
css = css.rstrip() + '\n' + BLOCK
CSS.write_text(css, encoding='utf-8')
print('455: first-open white labels outranking the ID rules, login body on 22dp')
