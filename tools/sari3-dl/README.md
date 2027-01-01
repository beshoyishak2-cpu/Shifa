# sari3-dl — صفحة تحميل تطبيق سريع

الغرض: الصفحة اللي العميل بينزّل منها التطبيق، على دومين سريع نفسه، بحيث **مفيش أي لينك GitHub بيظهر للعميل**.

- الصفحة: https://sari3.pages.dev/download
- الملف: https://sari3.pages.dev/saree.apk
- رقم النسخة للصفحة: https://sari3.pages.dev/latest.json (`build`, `version`, `size_mb`, `sha256`)
- مشروع Cloudflare Pages: `sari3` — الحساب `2417c6f3a2c102d61f0d215726b33028`

## اللي في المجلد

- `site/` = الموقع كله اللي بيترفع على Pages.
  - `download.html` صفحة التحميل.
  - `index.html` / `terms.html` / `privacy-policy.html` / `delete-account.html` = صفحات الموقع القديمة زي ما هي (لازم تترفع مع كل نشر، لأن كل نشر بيستبدل الموقع كله).
  - `_headers` بتحدد نوع ملف الـAPK واسمه عند التنزيل.
  - `latest.json` رقم النسخة الحالية وحجمها وبصمتها.
  - الـAPK **مش متخزن في الريبو** — `deploy.sh` بينزّله من GitHub releases وقت النشر.
- `deploy.sh <build>` = ينزّل APK البناء من releases، يتأكد من SHA-256 المعلن في `release-apk.sha256`، يحطه في `site/saree.apk`، يحدّث `latest.json` ورقم النسخة في `download.html`، وبعدين ينشر.

## طريقة النشر

### 1) بالتوكن (الأسهل، أمر واحد)

```bash
tools vault write-file --key password --name "Cloudflare token — sari3 pages" --return-channel app_chat
# بيرجع مسار في صندوق التنفيذ تحت /home/sandbox/.vault/... — صلاحيته 15 دقيقة من موافقة بشوي

CLOUDFLARE_TOKEN_FILE=/home/sandbox/.vault/<...>/password ./deploy.sh 540
rm -f /home/sandbox/.vault/<...>/password   # امسحه بعد ما تخلص
```

التوكن upload-only (Pages:Edit) فمش بيقدر يقرا الحساب؛ السكربت بيحط `CLOUDFLARE_ACCOUNT_ID` لوحده.

### 2) من غير توكن (من لوحة Cloudflare)

1. اعمل zip لمحتويات `site/` — الملفات في جذر الـzip مش في فولدر جواه.
2. افتح https://dash.cloudflare.com/2417c6f3a2c102d61f0d215726b33028/pages/view/sari3/deployments/new
3. ارفع الـzip، استنى «All files were successfully uploaded»، اختار **Production**، وبعدين **Save and deploy**.

## التأكد بعد كل رفع (متسيبها)

```bash
curl -s https://sari3.pages.dev/latest.json
curl -s -o /tmp/live.apk https://sari3.pages.dev/saree.apk && sha256sum /tmp/live.apk
# البصمة لازم تطابق اللي في latest.json واللي في release-apk.sha256 بتاع نفس البناء
for u in "" download terms privacy-policy delete-account; do curl -s -o /dev/null -w "/$u %{http_code}\n" https://sari3.pages.dev/$u; done
```

## قواعد

- النشر على موافقة بشوي. متعملش نشر من نفسك.
- الـAPK لازم يكون من `saree-store-<n>` (signed release)، مش debug.
- آخر نسخة مرفوعة: **540** — بصمة `8e7829064752c77882c6504f77dc9bbf15187454e0bccfd24428da7c851a8f46`.
