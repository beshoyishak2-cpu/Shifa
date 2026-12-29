#!/usr/bin/env python3
"""patch-486: شاشة تحديث إجبارية — العميل ميكملش غير لما يحدّث سريع.

- شاشة كاملة (مفيش تخطي ولا رجوع ولا شريط تابات) بتظهر بس لما يكون فيه إصدار أحدث منشور.
- آخر إصدار بيتقرأ من GitHub releases/latest (نفس مصدر تنبيه التحديث)، مفيش رقم ثابت في الكود.
- لو الفحص فشل (مفيش نت أو الـAPI وقع) الشاشة مش بتظهر والتطبيق بيفتح عادي.
- التصميم: أيقونة التطبيق الحقيقية فوق، عنوان كبير، سطر توضيحي، النسختين، وزرار برتقالي تحت خالص.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'src'
APP = SRC / 'App.tsx'
CSS = SRC / 'style.css'
GATE = SRC / 'SareeUpdateGate.tsx'

GATE_CODE = '''import { useEffect, useState } from 'react';
import { App as CapacitorApp } from '@capacitor/app';
import { Capacitor } from '@capacitor/core';

const RELEASES_API = 'https://api.github.com/repos/beshoyishak2-cpu/Shifa/releases/latest';
const DOWNLOAD_URL = 'https://github.com/beshoyishak2-cpu/Shifa/releases/latest';
const CACHE_KEY = 'saree3:latest-build-cache';
const CACHE_MS = 12 * 60 * 60 * 1000;

function buildFromRelease(tag: unknown, name?: unknown) {
  const t = String(tag || '') + ' ' + String(name || '');
  const m = /(\\d{2,6})(?!.*\\d)/.exec(t);
  return m ? Number(m[1]) : 0;
}

/** آخر إصدار منشور فعلاً — المصدر الوحيد لرقم النسخة. */
async function latestPublishedBuild(): Promise<number> {
  try {
    const raw = localStorage.getItem(CACHE_KEY);
    if (raw) {
      const j = JSON.parse(raw);
      const n = Number(j && j.n ? j.n : 0);
      if (n > 0 && Date.now() - Number((j && j.t) || 0) < CACHE_MS) return n;
    }
  } catch { /* كاش قديم */ }
  try {
    const ctl = typeof AbortController !== 'undefined' ? new AbortController() : null;
    const timer = ctl ? setTimeout(() => ctl.abort(), 5000) : null;
    const res = await fetch(RELEASES_API, { signal: ctl ? ctl.signal : undefined, headers: { Accept: 'application/vnd.github+json' } });
    if (timer) clearTimeout(timer);
    if (!res.ok) return 0;
    const j: any = await res.json();
    const n = buildFromRelease(j && j.tag_name, j && j.name);
    if (n > 0) { try { localStorage.setItem(CACHE_KEY, JSON.stringify({ n, t: Date.now() })); } catch { /* */ } }
    return n;
  } catch { return 0; }
}

/** رقم البناء اللي على الجهاز دلوقتي. */
async function installedBuild(fallback: string): Promise<number> {
  try {
    if (Capacitor.isNativePlatform()) {
      const info = await CapacitorApp.getInfo();
      const n = Number(String((info && info.version) || '').split('.').pop());
      if (Number.isFinite(n) && n > 0) return n;
    }
  } catch { /* نسخة ويب */ }
  const n = Number(String(fallback || '').replace(/\\D/g, ''));
  return Number.isFinite(n) ? n : 0;
}

export default function SareeUpdateGate({ currentBuild, dark }: { currentBuild: string; dark?: boolean }) {
  const [latest, setLatest] = useState(0);
  const [mine, setMine] = useState(0);

  useEffect(() => {
    let live = true;
    void (async () => {
      const [m, l] = await Promise.all([installedBuild(currentBuild), latestPublishedBuild()]);
      if (!live) return;
      setMine(m);
      setLatest(l);
    })();
    return () => { live = false; };
  }, [currentBuild]);

  const show = Boolean(latest && mine && latest > mine);

  useEffect(() => {
    if (!show) return;
    try { document.body.classList.add('s3-update-forced'); } catch { /* */ }
    return () => { try { document.body.classList.remove('s3-update-forced'); } catch { /* */ } };
  }, [show]);

  if (!show) return null;

  return (
    <div className={'s3-update-gate' + (dark ? ' dark' : '')} dir="rtl" role="dialog" aria-modal="true" aria-label="تحديث سريع">
      <div className="s3-ug-inner">
        <img className="s3-ug-icon" src="/brand/sari3-icon.png" alt="سريع" width={96} height={96} />
        <h1>لازم تحدّث سريع عشان تكمل</h1>
        <p>النسخة اللي عندك قديمة، والتحديث بياخد دقيقة.</p>
        <div className="s3-ug-vers">
          <span>نسختك: <b>1.0.{mine}</b></span>
          <span>الجديدة: <b>1.0.{latest}</b></span>
        </div>
      </div>
      <button className="s3-ug-btn" type="button" onClick={() => { try { window.open(DOWNLOAD_URL, '_blank', 'noopener'); } catch { /* */ } }}>حدّث التطبيق الآن</button>
    </div>
  );
}
'''

if not GATE.exists():
    GATE.write_text(GATE_CODE, encoding='utf-8')

app = APP.read_text(encoding='utf-8')
if 'SareeUpdateGate' not in app:
    anchor = "import { createPortal } from 'react-dom';"
    assert app.count(anchor) == 1, 'createPortal import anchor'
    app = app.replace(anchor, anchor + "\nimport SareeUpdateGate from './SareeUpdateGate';", 1)
    mount = "{role==='customer'&&(!modal||modal==='profile-fav')&&createPortal("
    assert app.count(mount) == 1, 'dock anchor'
    app = app.replace(mount, "<SareeUpdateGate currentBuild={SAREE_BUILD_TAG} dark={dark}/>\n " + mount, 1)
    APP.write_text(app, encoding='utf-8')

css = CSS.read_text(encoding='utf-8')
css_add = '''
/* patch-486: شاشة تحديث إجبارية */
.s3-update-gate{position:fixed;inset:0;z-index:2147483647;background:#fff;color:#0F172A;display:flex;flex-direction:column;padding:calc(28px + env(safe-area-inset-top,0px)) 24px calc(20px + env(safe-area-inset-bottom,0px));direction:rtl}
.s3-ug-inner{flex:1 1 auto;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;gap:12px;min-height:0}
.s3-ug-icon{width:96px;height:96px;border-radius:24px;box-shadow:0 10px 26px rgba(15,23,42,.18);display:block}
.s3-ug-inner h1{margin:10px 0 0;font-size:22px;line-height:1.5;font-weight:900;color:#0F172A}
.s3-ug-inner p{margin:0;font-size:14px;line-height:1.8;color:#5B6B7C}
.s3-ug-vers{display:flex;gap:8px;flex-wrap:wrap;justify-content:center;margin-top:6px}
.s3-ug-vers span{font-size:12px;font-weight:700;color:#0F172A;background:#F1F5F9;border-radius:999px;padding:6px 12px}
.s3-ug-btn{flex:0 0 auto;width:100%;height:54px;border:0;border-radius:16px;background:#FF5A1F;color:#fff;font:inherit;font-size:16px;font-weight:900;cursor:pointer}
body.s3-update-forced{overflow:hidden!important}
body.s3-update-forced .mobile-bottom-nav{display:none!important}
.s3-update-gate.dark{background:#0B101B;color:#EAF2FA}
.s3-update-gate.dark .s3-ug-inner h1{color:#EAF2FA}
.s3-update-gate.dark .s3-ug-inner p{color:#A9BCD6}
.s3-update-gate.dark .s3-ug-vers span{background:#16202E;color:#EAF2FA}
'''
if 'patch-486' not in css:
    css = css.rstrip() + '\n' + css_add
    CSS.write_text(css, encoding='utf-8')

print('patch-486 applied (forced update screen)')
