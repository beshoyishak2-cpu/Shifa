# -*- coding: utf-8 -*-
"""479: the version the app shows comes from the build, never a stale constant.

The Settings line and the update prompt read SAREE_BUILD_TAG. An earlier patch tried to stamp it
from GITHUB_RUN_NUMBER, but it runs before the constant exists, so the app kept shipping the
literal it was written with. This stamps it after every other patch, from APP_BUILD_NUMBER.
"""
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APP = ROOT / 'src' / 'App.tsx'

build = os.environ.get('APP_BUILD_NUMBER', '') or os.environ.get('GITHUB_RUN_NUMBER', '')
if not build.isdigit():
    print('479: no build number in the environment - build tag left as it is')
    raise SystemExit(0)

src = APP.read_text(encoding='utf-8')
new, count = re.subn(
    r"(?:const|let)\s+SAREE_BUILD_TAG\s*=\s*(['\"])[^'\"]*\1",
    "let SAREE_BUILD_TAG='%s'" % build,
    src,
    count=1,
)
if count:
    APP.write_text(new, encoding='utf-8')
    print('479: build tag stamped as %s' % build)
else:
    print('479: SAREE_BUILD_TAG not found in src/App.tsx - version left unchanged')
