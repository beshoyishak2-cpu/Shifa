#!/usr/bin/env python3
# 516: توحيد شكل القوايم على كل التطبيق (عميل، تاجر، مندوب، إدارة) —
# نفس الستايل اللي بشوي وافق عليه في شاشة «حسابي»: مربع أيقونة رمادي 32px،
# أيقونة 17px، نفس ارتفاع السطر والحشو والخط، ونفس ألوان الوضع الليلي.
# الشكل بس: مفيش تغيير منطق، ولا زر بيتشال، ولا أي حاجة في الداتابيز.
import pathlib

css_path = pathlib.Path('app-overlay/saree-rows-unified.css')
css = css_path.read_text(encoding='utf-8')
mark = '/* 516: توحيد شكل القوايم'

p = pathlib.Path('src/style.css')
s = p.read_text(encoding='utf-8')

# الصفوف اللي بنعتمد عليها لازم تكون موجودة قبل ما نحط الستايل الموحّد
for need in ('.saree-menu-row', '.saree-menu-ico', '.s3mm-row', '.saree-profile-card', '.s3-doc-ic'):
    if need not in s:
        raise SystemExit(f'patch-516: {need} missing from style.css')

i = s.find(mark)
if i >= 0:
    s = s[:i].rstrip() + '\n\n' + css
else:
    s = s.rstrip() + '\n\n' + css

p.write_text(s, encoding='utf-8')
print(f'patch-516: unified rows css applied ({len(css)} bytes)')
