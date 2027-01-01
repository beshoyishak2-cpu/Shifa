#!/bin/bash
# نشر صفحة تحميل سريع على sari3.pages.dev
# الاستخدام: ./deploy.sh <build> [project-name]
# مثال:      ./deploy.sh 538
#
# بيجيب الـAPK الرسمي للبناء من GitHub releases، يتأكد من SHA-256 المعلن،
# يحطه في الموقع بنفس الدومين (site/saree.apk)، يحدّث latest.json ورقم النسخة،
# وبعدين يرفع الموقع كله على Cloudflare Pages.
#
# التوكن: مسار ملف فيه مفتاح Cloudflare (سطر واحد) من الخزنة:
#   CLOUDFLARE_TOKEN_FILE=/path/to/token
set -euo pipefail
cd "$(dirname "$0")"

BUILD="${1:?usage: ./deploy.sh <build> [project]}"
PROJECT="${2:-sari3}"
REPO="beshoyishak2-cpu/Shifa"
TOKEN_FILE="${CLOUDFLARE_TOKEN_FILE:-}"
SITE=site

[ -n "$TOKEN_FILE" ] && [ -r "$TOKEN_FILE" ] || { echo "missing CLOUDFLARE_TOKEN_FILE"; exit 1; }

echo "== build $BUILD =="
BASE="https://github.com/$REPO/releases/download/saree-store-$BUILD"
curl -fsSL -o /tmp/apk-$BUILD.apk "$BASE/app-release.apk"
curl -fsSL -o /tmp/apk-$BUILD.sha256 "$BASE/release-apk.sha256"
WANT=$(cut -d' ' -f1 /tmp/apk-$BUILD.sha256 | head -1)
GOT=$(sha256sum /tmp/apk-$BUILD.apk | cut -d' ' -f1)
[ "$WANT" = "$GOT" ] || { echo "sha256 mismatch: want $WANT got $GOT"; exit 1; }
BYTES=$(stat -c%s /tmp/apk-$BUILD.apk)
SIZE_MB=$(( (BYTES + 1048575) / 1048576 ))
echo "apk ok: $BYTES bytes, sha256 $GOT"

cp /tmp/apk-$BUILD.apk "$SITE/saree.apk"
printf '{"build":%s,"version":"1.0.%s","size_mb":%s,"sha256":"%s","released":"%s"}\n' \
  "$BUILD" "$BUILD" "$SIZE_MB" "$GOT" "$(date +%F)" > "$SITE/latest.json"
sed -i -E "s|(<b id=\"ver\">)1\.0\.[0-9]+(</b>)|\11.0.$BUILD\2|" "$SITE/download.html"
grep -o 'id="ver">[^<]*' "$SITE/download.html"

echo "== deploying to project $PROJECT =="
if [ -x node_modules/.bin/wrangler ]; then WR=(node_modules/.bin/wrangler); else WR=(npx --yes wrangler@4); fi
CLOUDFLARE_API_TOKEN="$(cat "$TOKEN_FILE")" \
CLOUDFLARE_ACCOUNT_ID="${CLOUDFLARE_ACCOUNT_ID:-2417c6f3a2c102d61f0d215726b33028}" \
  "${WR[@]}" pages deploy "$SITE" --project-name "$PROJECT" --branch main --commit-dirty=true
