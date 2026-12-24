# 358: «الإبلاغ عن مشكلة» يبقى سطر جوه منيو «حسابي» تحت «الدعم والمساعدة» مباشرة،
# والزرار القديم اللي كان لوحده فوق سطر الإصدار يتشال هو وستايله. مفيش أي تغيير تاني في الشاشة.
from pathlib import Path

APP = Path('src/App.tsx')
CSS = Path('src/style.css')
s = APP.read_text(encoding='utf-8')
if 'الإبلاغ عن مشكلة' in s:
    print('issue row 358: already applied')
    raise SystemExit(0)

SUPPORT = '<button className="saree-menu-row" onClick={()=>setTab(\'support\')}><span className="saree-menu-ico"><MessageCircle size={18}/></span><b>الدعم والمساعدة</b><ChevronLeft size={17} className="saree-menu-chev"/></button>'
ROW = '<button className="saree-menu-row" onClick={()=>setTab(\'issue-log\')}><span className="saree-menu-ico"><Bug size={18}/></span><b>الإبلاغ عن مشكلة</b><ChevronLeft size={17} className="saree-menu-chev"/></button>'
if SUPPORT not in s:
    raise SystemExit('support row anchor not found')
s = s.replace(SUPPORT, SUPPORT + ROW, 1)

OLD_LINK = '<button className="saree-issue-link" onClick={()=>setTab(\'issue-log\')}>سجل المشاكل</button>'
if OLD_LINK not in s:
    raise SystemExit('old issue link not found')
s = s.replace(OLD_LINK, '', 1)

ICONS = 'import { Gift, Grid2X2, Coffee,'
if ICONS not in s:
    raise SystemExit('lucide import anchor not found')
s = s.replace(ICONS, 'import { Bug, Gift, Grid2X2, Coffee,', 1)
APP.write_text(s, encoding='utf-8')

css = CSS.read_text(encoding='utf-8')
drop = [
    '.saree-issue-link{align-self:center;background:none;border:0;color:#84909D;font:inherit;font-size:11px;text-decoration:underline}\n',
    '.app.dark .saree-issue-link{color:var(--muted)}\n',
    '.saree-issue-link{align-self:center;background:#F5F7FA;border:1px solid #E3E9EF;border-radius:999px;color:#5B6B7C;font:inherit;font-size:11px;font-weight:700;padding:9px 16px;text-decoration:none;margin-top:6px}\n',
    '.app.dark .saree-issue-link{background:#0A2A45;border-color:#12395A;color:#A5AEB7}\n',
]
for rule in drop:
    if rule not in css:
        raise SystemExit('css rule not found: ' + rule[:60])
    css = css.replace(rule, '', 1)

shared = [
    ('.link-more,.saree-issue-link{position:relative}', '.link-more{position:relative}'),
    ('.link-more::after,.saree-issue-link::after{content:"";position:absolute;inset:-9px -6px}',
     '.link-more::after{content:"";position:absolute;inset:-9px -6px}'),
]
for old, new in shared:
    if old not in css:
        raise SystemExit('shared css rule not found: ' + old[:50])
    css = css.replace(old, new, 1)
CSS.write_text(css, encoding='utf-8')
print('issue row 358: applied')
