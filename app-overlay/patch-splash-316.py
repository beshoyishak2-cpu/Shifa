#!/usr/bin/env python3
"""سبلاش أندرويد: كحلي سادة بدون أيقونة (قرار المالك 2026-12-25).

بيتظبط بعد ما Capacitor يولد مشروع أندرويد في CI. الفكرة:
- نعمل drawable اسمه splash_blank = مستطيل كحلي #042B4E.
- نخلي ثيم الإقلاع يستخدمه كخلفية بدل صورة السبلاش.
- وعلى أندرويد ١٢+ (values-v31) نحدد خلفية النظام بنفس اللون والأيقونة على splash_blank
  عشان النظام ما يرسمش أيقونة التطبيق في دايرة.
- لو الثيم مش موجود أو الملفات مختلفة، السكربت بيقول كده وبيسيب المشروع زي ما هو (مش بيكسر البناء).
Idempotent: تشغيله مرتين بيدي نفس النتيجة.
"""
import pathlib
import re
import sys

NAVY = '#042B4E'
RES = pathlib.Path('android/app/src/main/res')
VALUES = RES / 'values' / 'styles.xml'
V31 = RES / 'values-v31' / 'styles.xml'
DRAWABLE = RES / 'drawable' / 'splash_blank.xml'
THEME = 'AppTheme.NoActionBarLaunch'

BLANK = ('<?xml version="1.0" encoding="utf-8"?>\n'
         '<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">\n'
         f'    <solid android:color="{NAVY}" />\n'
         '</shape>\n')


def read(p: pathlib.Path) -> str:
    return p.read_text(encoding='utf-8')


def write(p: pathlib.Path, text: str) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding='utf-8')


def style_block(xml: str, name: str):
    m = re.search(r'<style\s+name="%s"[^>]*>(.*?)</style>' % re.escape(name), xml, re.S)
    return m


def set_item(block: str, item: str, value: str) -> str:
    """يضيف أو يستبدل <item name="...">value</item> جوه بلوك ستايل."""
    pattern = re.compile(r'<item\s+name="%s"[^>]*>.*?</item>' % re.escape(item), re.S)
    new = f'<item name="{item}">{value}</item>'
    if pattern.search(block):
        return pattern.sub(new, block)
    return block.rstrip() + '\n        ' + new + '\n    '


def main() -> int:
    if not VALUES.exists():
        print('splash: مفيش values/styles.xml — سيبت المشروع زي ما هو')
        return 0

    write(DRAWABLE, BLANK)
    print('splash: كتبت', DRAWABLE)

    xml = read(VALUES)
    m = style_block(xml, THEME)
    if not m:
        print('splash: مفيش ثيم', THEME, '— سيبت المشروع زي ما هو')
        return 0

    block = m.group(1)
    block = set_item(block, 'android:background', '@drawable/splash_blank')
    xml = xml[:m.start(1)] + block + xml[m.end(1):]
    write(VALUES, xml)
    print('splash: values/styles.xml اتظبط (windowBackground = splash_blank)')

    v31 = ('<?xml version="1.0" encoding="utf-8"?>\n'
           '<resources>\n'
           f'    <style name="{THEME}" parent="Theme.SplashScreen">\n'
           f'        <item name="android:background">@drawable/splash_blank</item>\n'
           f'        <item name="windowSplashScreenBackground">{NAVY}</item>\n'
           '        <item name="windowSplashScreenAnimatedIcon">@drawable/splash_blank</item>\n'
           '        <item name="postSplashScreenTheme">@style/AppTheme.NoActionBar</item>\n'
           '    </style>\n'
           '</resources>\n')
    write(V31, v31)
    print('splash: كتبت values-v31/styles.xml (أندرويد ١٢+: خلفية كحلي وأيقونة سادة)')

    # تأكيد إن اللي اتكتب صح
    for p in (VALUES, V31):
        t = read(p)
        if 'splash_blank' not in t:
            print('splash: تحذير —', p, 'مفيهوش splash_blank')
            return 1
    print('splash: تمام')
    return 0


if __name__ == '__main__':
    sys.exit(main())
