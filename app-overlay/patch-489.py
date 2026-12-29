#!/usr/bin/env python3
"""patch-489: فحص التحديث يتكرر بسرعة — كاش ١٠ دقايق + إعادة فحص لما التطبيق يرجع من الخلفية.

- الكاش بقى ١٠ دقايق بدل ١٢ ساعة.
- لما التطبيق يرجع للواجهة (resume / appStateChange) بنعمل فحص فوري بيتخطى الكاش.
- نفس السلوك الآمن: لو الفحص فشل الرقم بيرجع ٠ والشاشة متظهرش (مفيش قفل).
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GATE = ROOT / 'src' / 'SareeUpdateGate.tsx'
src = GATE.read_text(encoding='utf-8')

if 'patch-489' not in src:
    old_cache = "const CACHE_MS = 12 * 60 * 60 * 1000;"
    assert old_cache in src, 'cache anchor'
    src = src.replace(old_cache, "const CACHE_MS = 10 * 60 * 1000; /* patch-489: كاش ١٠ دقايق */", 1)

    old_sig = "async function latestPublishedBuild(): Promise<number> {\n  try {\n    const raw = localStorage.getItem(CACHE_KEY);"
    assert old_sig in src, 'cache read anchor'
    new_sig = ("async function latestPublishedBuild(force = false): Promise<number> {\n"
               "  try {\n"
               "    if (force) throw new Error('skip-cache');\n"
               "    const raw = localStorage.getItem(CACHE_KEY);")
    src = src.replace(old_sig, new_sig, 1)

    old_effect = """  useEffect(() => {
    let live = true;
    void (async () => {
      const [m, l] = await Promise.all([installedBuild(currentBuild), latestPublishedBuild()]);
      if (!live) return;
      setMine(m);
      setLatest(l);
    })();
    return () => { live = false; };
  }, [currentBuild]);"""
    assert old_effect in src, 'effect anchor'
    new_effect = """  useEffect(() => {
    let live = true;
    const check = async (force: boolean) => {
      const [m, l] = await Promise.all([installedBuild(currentBuild), latestPublishedBuild(force)]);
      if (!live) return;
      setMine(m);
      setLatest(l);
    };
    void check(false);
    /* patch-489: إعادة الفحص لما التطبيق يرجع من الخلفية، وبتتخطى الكاش */
    let handle: { remove: () => Promise<void> } | undefined;
    if (Capacitor.isNativePlatform()) {
      void CapacitorApp.addListener('appStateChange', (st: { isActive: boolean }) => {
        if (st && st.isActive) void check(true);
      }).then((h) => { if (live) handle = h; else void h.remove(); }).catch(() => { /* */ });
    } else {
      const onVis = () => { if (document.visibilityState === 'visible') void check(true); };
      document.addEventListener('visibilitychange', onVis);
      return () => { live = false; document.removeEventListener('visibilitychange', onVis); };
    }
    return () => { live = false; if (handle) void handle.remove(); };
  }, [currentBuild]);"""
    src = src.replace(old_effect, new_effect, 1)
    GATE.write_text(src, encoding='utf-8')

print('patch-489 applied (10-minute cache + re-check on resume)')
