#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""أذونات الكاميرا وقراءة الصور في AndroidManifest بعد ما Capacitor يولّد مجلد android.
بلوجن @capacitor/camera محتاج CAMERA و READ_MEDIA_IMAGES (وأندرويد أقدم: READ_EXTERNAL_STORAGE).
Idempotent — بيشتغل على المانيفست الناتج من cap add/sync، مش على ملفات مصدر."""
import pathlib, sys

MAN = pathlib.Path('android/app/src/main/AndroidManifest.xml')
if not MAN.exists():
    print('camera-perms: no AndroidManifest (skip)')
    sys.exit(0)

s = MAN.read_text(encoding='utf-8')
need = [
    ('android.permission.CAMERA', '<uses-permission android:name="android.permission.CAMERA" />'),
    ('android.permission.READ_MEDIA_IMAGES', '<uses-permission android:name="android.permission.READ_MEDIA_IMAGES" />'),
    ('android.permission.READ_EXTERNAL_STORAGE',
     '<uses-permission android:name="android.permission.READ_EXTERNAL_STORAGE" android:maxSdkVersion="32" />'),
]
added = []
for name, tag in need:
    if name in s:
        continue
    anchor = '</manifest>'
    if anchor not in s:
        raise SystemExit('camera-perms: manifest has no </manifest>')
    s = s.replace(anchor, '    ' + tag + '\n' + anchor, 1)
    added.append(name)

if added:
    MAN.write_text(s, encoding='utf-8')
    print('camera-perms: added ' + ', '.join(added))
else:
    print('camera-perms: already present')
