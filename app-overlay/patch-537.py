#!/usr/bin/env python3
"""537 — شاشة التحديث بقت من إعداداتنا في الداتابيز، وتحكم من لوحة الإدارة.

1. رقم «النسخة الجديدة» بيتقرأ من saree_app_config.latest_android_build (مش من GitHub API).
   اتشال كاش الـ١٢ ساعة بتاع GitHub خلاص.
2. مفتاح فاضي أو مش موجود = مفيش شاشة تحديث ومفيش شريط «نسخة جديدة».
3. الزرار بينزّل الـAPK مباشرة من releases/latest/download/app-release.apk.
4. خانة في لوحة الإدارة (تبويب «التشغيل») بتحفظ رقم الإصدار في نفس المفتاح.
"""

from pathlib import Path

SRC = Path('src')
GATE = SRC / 'SareeUpdateGate.tsx'
NOTICE = SRC / 'SareeUpdateNotice.tsx'
SETTINGS = SRC / 'SareeSettings.tsx'

APK_URL = 'https://github.com/beshoyishak2-cpu/Shifa/releases/latest/download/app-release.apk'

GATE_CODE = '''import { useEffect, useState } from 'react';
import { App as CapacitorApp } from '@capacitor/app';
import { Capacitor } from '@capacitor/core';
import { supabase } from './lib/supabase';

/** 537: لينك تحميل مباشر — بضغطة واحدة بينزّل الـAPK، مش صفحة إصدارات. */
const DOWNLOAD_URL = '%(apk)s';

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

/**
 * 537: آخر إصدار بقى من إعداداتنا في الداتابيز (saree_app_config.latest_android_build).
 * مفيش قيمة أو القيمة فاضية = مفيش شاشة تحديث خالص.
 */
async function latestPublishedBuild(): Promise<number> {
  try {
    if (!supabase) return 0;
    const { data, error } = await supabase
      .from('saree_app_config')
      .select('value')
      .eq('key', 'latest_android_build')
      .limit(1);
    if (error) return 0;
    const raw = Array.isArray(data) && data[0] ? (data[0] as any).value : null;
    const n = Number(raw);
    return Number.isFinite(n) && n > 0 ? n : 0;
  } catch { return 0; }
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
''' % {'apk': APK_URL}

GATE.write_text(GATE_CODE, encoding='utf-8')


def rep(path: Path, old: str, new: str, count: int = 1) -> None:
    text = path.read_text(encoding='utf-8')
    found = text.count(old)
    if found != count:
        raise SystemExit(f'patch-537: expected {count} match(es) of {old[:70]!r} in {path}, found {found}')
    path.write_text(text.replace(old, new), encoding='utf-8')


# الشريط الصغير: نفس اللينك المباشر
rep(NOTICE, "const RELEASES = 'https://github.com/beshoyishak2-cpu/Shifa/releases/latest';",
    "const RELEASES = '%s';" % APK_URL)

# لوحة الإدارة: حالة + قراءة + حفظ
rep(SETTINGS, '  const [pauseBusy, setPauseBusy] = useState(false);',
    "  const [pauseBusy, setPauseBusy] = useState(false);\n"
    "  const [latestBuild, setLatestBuild] = useState('');\n"
    "  const [buildMsg, setBuildMsg] = useState('');")

rep(SETTINGS,
    "    if (cfg.error) setNeedSql(true);\n    else setPhone(String((cfg.data as any)?.value ?? ''));",
    "    if (cfg.error) setNeedSql(true);\n    else setPhone(String((cfg.data as any)?.value ?? ''));\n"
    "    const lb = await supabase.from('saree_app_config').select('value').eq('key', 'latest_android_build').maybeSingle();\n"
    "    if (!lb.error) setLatestBuild(String((lb.data as any)?.value ?? ''));")

rep(SETTINGS, '  const load = async () => {',
    "  const saveLatestBuild = async () => {\n"
    "    if (!supabase) return;\n"
    "    const raw = latestBuild.trim();\n"
    "    if (raw !== '' && !/^\\d{1,6}$/.test(raw)) { setBuildMsg('اكتب رقم بناء صحيح (أرقام بس)'); return; }\n"
    "    setSaving(true);\n"
    "    try {\n"
    "      const { error } = await supabase.from('saree_app_config').upsert(\n"
    "        { key: 'latest_android_build', value: raw === '' ? '' : Number(raw), updated_at: new Date().toISOString() },\n"
    "        { onConflict: 'key' }\n"
    "      );\n"
    "      setBuildMsg(error ? ('تعذر الحفظ: ' + err(error)) : (raw === '' ? 'تم المسح — مش هيظهر تنبيه ولا شاشة تحديث' : ('تم الحفظ — أي نسخة أقدم من ' + raw + ' هتشوف شاشة تحديث')));\n"
    "    } finally { setSaving(false); }\n"
    "  };\n\n  const load = async () => {")

rep(SETTINGS,
    "    {sTab === 'ops' && <>\n      <SareeCancelSwitch/>",
    "    {sTab === 'ops' && <>\n"
    "      <div className=\"saree-profile-card\" style={{ display: 'grid', gap: 8, marginBottom: 12 }}>\n"
    "        <b>رقم آخر إصدار للتطبيق</b>\n"
    "        <span style={{ fontSize: 12, opacity: 0.8, lineHeight: 1.8 }}>أي عميل نسخته أقدم من الرقم ده هتشوفله شاشة «لازم تحدّث سريع». سيبها فاضية = مفيش تنبيه ولا شاشة خالص.</span>\n"
    "        <input value={latestBuild} onChange={e => setLatestBuild(e.target.value)} inputMode=\"numeric\" placeholder=\"مثال: 537\" dir=\"ltr\" />\n"
    "        <button className=\"primary full\" disabled={saving} onClick={() => void saveLatestBuild()}>{saving ? 'جاري الحفظ...' : 'حفظ رقم الإصدار'}</button>\n"
    "        {buildMsg && <span style={{ fontSize: 12 }}>{buildMsg}</span>}\n"
    "      </div>\n"
    "      <SareeCancelSwitch/>")

print('patch-537: ok — gate reads saree_app_config, direct APK link, admin field')
