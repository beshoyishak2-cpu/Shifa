#!/usr/bin/env python3
"""Adds the Google sign-in deep link scheme to the Android manifest.

Supabase sends the OAuth result to com.sari3.app://login-callback/, and the
Capacitor App plugin only receives it when MainActivity declares that scheme.
Safe to run more than once.
"""
from pathlib import Path
import sys

MANIFEST = Path("android/app/src/main/AndroidManifest.xml")
SCHEME = "com.sari3.app"
HOST = "login-callback"

FILTER = """<intent-filter>
    <action android:name="android.intent.action.VIEW" />
    <category android:name="android.intent.category.DEFAULT" />
    <category android:name="android.intent.category.BROWSABLE" />
    <data android:scheme="%s" android:host="%s" />
</intent-filter>
""" % (SCHEME, HOST)


def main() -> int:
    if not MANIFEST.exists():
        print("android manifest not found - skipping sign-in deep link", file=sys.stderr)
        return 0
    text = MANIFEST.read_text(encoding="utf-8")
    if 'android:scheme="%s"' % SCHEME in text:
        print("sign-in deep link already declared")
        return 0

    marker = '<activity'
    start = text.find(marker)
    while start >= 0:
        end = text.find('</activity>', start)
        if end < 0:
            break
        block = text[start:end]
        if 'MainActivity' in block:
            line_start = text.rfind('\n', 0, end) + 1
            indent = text[line_start:end]
            indent = indent if indent.strip() == '' else '            '
            body = ''.join(indent + line + '\n' for line in FILTER.strip().split('\n'))
            updated = text[:line_start] + body + text[line_start:]
            MANIFEST.write_text(updated, encoding="utf-8")
            print("declared %s://%s/ on MainActivity" % (SCHEME, HOST))
            return 0
        start = text.find(marker, end)
    print("MainActivity not found in the manifest", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
