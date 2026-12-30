#!/usr/bin/env python3
"""saree latest-build check

يقارن أعلى رقم بناء منشور (release tag بشكل saree-store-<n>) بقيمة
saree_app_config.latest_android_build في قاعدة البيانات، ويصلّح القيمة لو متأخرة.

الاستخدام (من جذر الريبو):
    python3 scripts/latest-build-check.py            # يصلّح لو متأخر
    python3 scripts/latest-build-check.py --dry-run  # يقرا ويقارن بس من غير كتابة
    python3 scripts/latest-build-check.py --json     # نفس النتيجة بصيغة JSON

المفاتيح: بيقراها من /home/sandbox/.vault/ تلقائيًا، أو من
GITHUB_TOKEN و SUPABASE_ACCESS_TOKEN لو موجودين في البيئة.

كود الخروج: 0 لو مطابق أو اتصلح، 2 لو حصل خطأ (الفحص مش قادر يقرا أو يكتب).
بيطبع دايمًا سطر واحد عربي جاهز يتحط في تقرير الصبح.
"""

import argparse
import glob
import json
import os
import re
import sys
import urllib.error
import urllib.request

REPO = "beshoyishak2-cpu/Shifa"
PROJECT_REF = "qfweejmqooojsedsypen"
CONFIG_KEY = "latest_android_build"
TAG_RE = re.compile(r"^saree-store-(\d+)$")


def read_secret(pattern, env_name):
    val = os.environ.get(env_name, "").strip()
    if val:
        return val
    for path in sorted(glob.glob(pattern), reverse=True):
        try:
            with open(path, encoding="utf-8") as fh:
                got = fh.read().strip()
            if got:
                return got
        except OSError:
            continue
    return ""


def http_json(url, token, method="GET", body=None, headers=None):
    hdrs = {"Authorization": "Bearer " + token, "Accept": "application/json"}
    if headers:
        hdrs.update(headers)
    data = None
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        hdrs["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=hdrs, method=method)
    with urllib.request.urlopen(req, timeout=40) as resp:
        raw = resp.read().decode("utf-8")
    return json.loads(raw) if raw.strip() else None


def sql(token, statement):
    return http_json(
        "https://api.supabase.com/v1/projects/%s/database/query" % PROJECT_REF,
        token,
        method="POST",
        body={"query": statement},
    )


def published_build(gh_token):
    best = None
    page = 1
    while page <= 5:
        releases = http_json(
            "https://api.github.com/repos/%s/releases?per_page=100&page=%d" % (REPO, page),
            gh_token,
        ) or []
        for rel in releases:
            m = TAG_RE.match(str(rel.get("tag_name") or ""))
            if m:
                n = int(m.group(1))
                if best is None or n > best:
                    best = n
        if len(releases) < 100:
            break
        page += 1
    return best


def current_config(sb_token):
    rows = sql(
        sb_token,
        "select value from public.saree_app_config where key = '%s';" % CONFIG_KEY,
    ) or []
    if not rows:
        return None
    return rows[0].get("value")


def set_config(sb_token, build):
    sql(
        sb_token,
        "update public.saree_app_config set value = '%d'::jsonb, updated_at = now() "
        "where key = '%s';" % (build, CONFIG_KEY),
    )
    return current_config(sb_token)


def main():
    ap = argparse.ArgumentParser(description="sync saree latest_android_build with the newest release")
    ap.add_argument("--dry-run", action="store_true", help="read and compare only")
    ap.add_argument("--json", action="store_true", help="print the result as JSON")
    args = ap.parse_args()

    gh_token = read_secret("/home/sandbox/.vault/github-token-shifa-repo-2-*/password", "GITHUB_TOKEN")
    sb_token = read_secret("/home/sandbox/.vault/supabase-access-token-2-*/password", "SUPABASE_ACCESS_TOKEN")

    def fail(msg):
        line = "رقم آخر إصدار: تعذّر الفحص — " + msg
        print(json.dumps({"ok": False, "error": msg, "line": line}, ensure_ascii=False) if args.json else line)
        return 2

    if not gh_token:
        return fail("مفيش توكن جيت هاب في المخزن")
    if not sb_token:
        return fail("مفيش توكن سوبابيز في المخزن")

    try:
        newest = published_build(gh_token)
    except (urllib.error.URLError, urllib.error.HTTPError, ValueError) as exc:
        return fail("قراءة releases فشلت (%s)" % exc)
    if newest is None:
        return fail("مفيش أي release بالشكل saree-store-<n>")

    try:
        current = current_config(sb_token)
    except (urllib.error.URLError, urllib.error.HTTPError, ValueError) as exc:
        return fail("قراءة saree_app_config فشلت (%s)" % exc)
    if current is None:
        return fail("مفيش صف latest_android_build في saree_app_config")

    try:
        current_n = int(current)
    except (TypeError, ValueError):
        return fail("قيمة latest_android_build مش رقم (%r)" % (current,))

    if current_n == newest:
        line = "رقم آخر إصدار: المنشور %d · الكونفيج %d · مطابق، مفيش حاجة." % (newest, current_n)
        print(json.dumps({"ok": True, "changed": False, "published": newest, "config": current_n, "line": line}, ensure_ascii=False) if args.json else line)
        return 0

    if current_n > newest:
        line = "رقم آخر إصدار: الكونفيج %d أعلى من المنشور %d — مش هينزل، راجعه." % (current_n, newest)
        print(json.dumps({"ok": True, "changed": False, "published": newest, "config": current_n, "line": line}, ensure_ascii=False) if args.json else line)
        return 0

    if args.dry_run:
        line = "رقم آخر إصدار: المنشور %d · الكونفيج %d · متأخر (dry-run، مفيش كتابة)." % (newest, current_n)
        print(json.dumps({"ok": True, "changed": False, "dry_run": True, "published": newest, "config": current_n, "line": line}, ensure_ascii=False) if args.json else line)
        return 0

    try:
        after = set_config(sb_token, newest)
    except (urllib.error.URLError, urllib.error.HTTPError, ValueError) as exc:
        return fail("تحديث latest_android_build فشل (%s)" % exc)

    try:
        after_n = int(after)
    except (TypeError, ValueError):
        return fail("بعد التحديث القيمة مش رقم (%r)" % (after,))

    if after_n != newest:
        return fail("بعد التحديث القيمة %d مش %d" % (after_n, newest))

    line = "رقم آخر إصدار: كان %d · المنشور %d · اتصلح لـ %d (اتأكد بالقراءة)." % (current_n, newest, after_n)
    print(json.dumps({"ok": True, "changed": True, "published": newest, "before": current_n, "config": after_n, "line": line}, ensure_ascii=False) if args.json else line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
