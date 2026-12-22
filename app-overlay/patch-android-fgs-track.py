#!/usr/bin/env python3
"""تجهيز أندرويد لخدمة التتبع اللي بتكمل والتطبيق مقفول.

بيتسمى بعد `npx cap add android` وقبل `npx cap sync android`، وبيكمل شغل
patch-android-background-location.py (اللي بيضيف أذونات الموقع والإشعار).

اللي بيعمله:
1) بينسخ كود الخدمة الأصلية (SareeTrackService / SareeTrackPlugin / SareeTrackCore)
   جوّه مشروع أندرويد بنفس اسم الباكدج بتاع التطبيق.
2) بيسجل البلجن في MainActivity عشان الجافاسكريبت تقدر تنادي start/stop.
3) بيعلن الخدمة في AndroidManifest.xml بنوع location وstopWithTask=false
   (يعني ما تتقفلش لما المندوب يشيل التطبيق من قايمة التطبيقات).
4) بيضيف مكتبة play-services-location اللازمة لقراءة الموقع.
5) بيضيف أيقونة الإشعار.

السكربت آمن لو اتشغّل مرتين، وبيقف بخطأ واضح لو أي خطوة ما نفعش تتطبق.
"""
from pathlib import Path
import re
import shutil
import sys

ROOT = Path("android")
APP = ROOT / "app"
GRADLE = APP / "build.gradle"
MANIFEST = APP / "src" / "main" / "AndroidManifest.xml"
OVERLAY = Path("app-overlay")

SOURCES = ["SareeTrackCore.java", "SareeTrackService.java", "SareeTrackPlugin.java"]
PLAY_SERVICES = 'implementation "com.google.android.gms:play-services-location:21.0.1"'

NOTIFICATION_ICON = """<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="24dp"
    android:height="24dp"
    android:viewportWidth="24"
    android:viewportHeight="24">
    <path
        android:fillColor="#FFFFFFFF"
        android:pathData="M12,2C8.13,2 5,5.13 5,9c0,5.25 7,13 7,13s7,-7.75 7,-13c0,-3.87 -3.13,-7 -7,-7zM12,11.5c-1.38,0 -2.5,-1.12 -2.5,-2.5s1.12,-2.5 2.5,-2.5 2.5,1.12 2.5,2.5 -1.12,2.5 -2.5,2.5z" />
</vector>
"""

SERVICE_XML = (
    '        <service\n'
    '            android:name=".{cls}"\n'
    '            android:enabled="true"\n'
    '            android:exported="false"\n'
    '            android:foregroundServiceType="location"\n'
    '            android:stopWithTask="false" />\n'
)

PERMISSIONS = [
    "android.permission.ACCESS_FINE_LOCATION",
    "android.permission.ACCESS_COARSE_LOCATION",
    "android.permission.FOREGROUND_SERVICE",
    "android.permission.FOREGROUND_SERVICE_LOCATION",
    "android.permission.POST_NOTIFICATIONS",
]


def fail(message):
    print("ERROR: " + message)
    sys.exit(1)


if not APP.is_dir():
    fail("مجلد android/app مش موجود، شغّل npx cap add android الأول")

# ---------------------------------------------------------------- package name
gradle_text = GRADLE.read_text(encoding="utf-8")
match = re.search(r'applicationId\s+"([^"]+)"', gradle_text)
if not match:
    fail("مش لاقي applicationId في android/app/build.gradle")
package = match.group(1)
print("android package: " + package)

java_root = APP / "src" / "main" / "java"
package_dir = java_root.joinpath(*package.split("."))

main_activity = next(iter(APP.glob("src/main/java/**/MainActivity.java")), None)
if main_activity is None:
    fail("مش لاقي MainActivity.java في مشروع أندرويد")
if main_activity.parent != package_dir:
    package_dir = main_activity.parent

# ------------------------------------------------------------------- java files
package_dir.mkdir(parents=True, exist_ok=True)
for name in SOURCES:
    source = OVERLAY / name
    if not source.is_file():
        fail("ملف الكود مش موجود: " + str(source))
    text = source.read_text(encoding="utf-8")
    text = re.sub(r"^package\s+[a-zA-Z0-9_.]+;", "package " + package + ";", text, count=1, flags=re.M)
    if ("package " + package + ";") not in text:
        fail("مش قادر أظبط الباكدج في " + name)
    target = package_dir / name
    target.write_text(text, encoding="utf-8")
    print("copied " + name + " -> " + str(target.relative_to(ROOT)))

# ------------------------------------------------------------------ MainActivity
activity = main_activity.read_text(encoding="utf-8")
if "SareeTrackPlugin" not in activity:
    if "import android.os.Bundle;" not in activity:
        activity = activity.replace(
            "import com.getcapacitor.BridgeActivity;",
            "import android.os.Bundle;\n\nimport com.getcapacitor.BridgeActivity;",
            1,
        )
        if "import android.os.Bundle;" not in activity:
            fail("مش قادر أضيف import Bundle في MainActivity")
    if "{" not in activity:
        fail("MainActivity شكله غريب، مش لاقي جسم الكلاس")
    body = (
        "\n    @Override\n"
        "    public void onCreate(Bundle savedInstanceState) {\n"
        "        registerPlugin(SareeTrackPlugin.class);\n"
        "        super.onCreate(savedInstanceState);\n"
        "    }\n"
    )
    # بنحط onCreate جوه الكلاس قبل آخر قوس
    index = activity.rstrip().rfind("}")
    if index < 0:
        fail("مش لاقي آخر قوس في MainActivity")
    activity = activity[:index] + body + activity[index:]
    main_activity.write_text(activity, encoding="utf-8")
    print("MainActivity: سجلنا SareeTrackPlugin")
else:
    print("MainActivity: البلجن متسجل بالفعل")

# -------------------------------------------------------------------- manifest
manifest = MANIFEST.read_text(encoding="utf-8")
changed = False

missing = [p for p in PERMISSIONS if p not in manifest]
if missing:
    block = "".join('    <uses-permission android:name="%s" />\n' % p for p in missing)
    manifest = manifest.replace("<application", block + "    <application", 1)
    changed = True
    print("AndroidManifest: أذونات " + ", ".join(missing))

if "SareeTrackService" not in manifest:
    if "</application>" not in manifest:
        fail("مش لاقي </application> في المانيفست")
    manifest = manifest.replace("</application>", SERVICE_XML.format(cls="SareeTrackService") + "    </application>", 1)
    changed = True
    print("AndroidManifest: أعلنا SareeTrackService (foregroundServiceType=location, stopWithTask=false)")

if changed:
    MANIFEST.write_text(manifest, encoding="utf-8")

manifest = MANIFEST.read_text(encoding="utf-8")
if "SareeTrackService" not in manifest:
    fail("الخدمة مش متسجلة في المانيفست")
if 'android:stopWithTask="false"' not in manifest:
    fail("stopWithTask=false مش موجود — الخدمة هتتقفل مع التطبيق")
if 'android:foregroundServiceType="location"' not in manifest:
    fail("foregroundServiceType=location مش موجود")
for permission in PERMISSIONS:
    if permission not in manifest:
        fail("الإذن مش موجود: " + permission)

# ---------------------------------------------------------------------- gradle
gradle_text = GRADLE.read_text(encoding="utf-8")
if "play-services-location" not in gradle_text:
    anchor = "implementation project(':capacitor-android')"
    if anchor not in gradle_text:
        fail("مش لاقي مكان dependencies في android/app/build.gradle")
    gradle_text = gradle_text.replace(anchor, anchor + "\n    " + PLAY_SERVICES, 1)
    GRADLE.write_text(gradle_text, encoding="utf-8")
    print("build.gradle: ضفنا play-services-location")
else:
    print("build.gradle: play-services-location موجود")

if "play-services-location" not in GRADLE.read_text(encoding="utf-8"):
    fail("مكتبة play-services-location مش اتضافت")

# ----------------------------------------------------------------------- icon
icon = APP / "src" / "main" / "res" / "drawable" / "ic_saree_track.xml"
icon.parent.mkdir(parents=True, exist_ok=True)
if not icon.is_file():
    icon.write_text(NOTIFICATION_ICON, encoding="utf-8")
    print("res/drawable: ضفنا أيقونة الإشعار ic_saree_track")

for path in [package_dir / name for name in SOURCES] + [icon, MANIFEST, GRADLE]:
    if not path.is_file():
        fail("ملف ناقص بعد التجهيز: " + str(path))

print("تم: خدمة التتبع الأصلية جاهزة في مشروع أندرويد")
