#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
428 — مفتاح «بانر التطبيق» (بانر سريع) في شاشة الإعلانات.

- المفتاح بيتخزن في saree_app_config تحت app_banner_enabled ('1'/'0') — مفتاح/قيمة، مفيش عمود جديد.
- لما يبقى مخفي ومعاه إعلانات متاجر: الكاروسيل بيلف إعلانات المتاجر بس، والنقط بتتظبط.
- لو الإعلانات كمان مقفولة (مفيش أي سلايد): بانر التطبيق بيرجع تلقائي — مفيش كاروسيل فاضي.
- لما يبقى ظاهر: زي ما هو بالظبط.
   Idempotent.
"""
import pathlib, sys

ROOT = pathlib.Path('.')
APP = ROOT / 'src' / 'App.tsx'
ADS = ROOT / 'src' / 'SareeAds.tsx'
MARK = 's3-app-banner-428'

s = APP.read_text(encoding='utf-8')

if MARK in s:
    print('428: App.tsx already applied')
else:
    old = ("const heroSlides=heroAds.filter(adLive).sort((a:any,b:any)=>(Date.parse(String((b&&b.starts_at)||''))||0)-"
           "(Date.parse(String((a&&a.starts_at)||''))||0));const heroTotal=heroSlides.length+1;")
    if old not in s:
        raise SystemExit('428: heroTotal anchor missing in App.tsx')
    new = (
        "/* " + MARK + ": مفتاح «بانر التطبيق» — لو مخفي بيلف مكانه إعلانات المتاجر بس، ولو مفيش إعلانات يرجع تلقائي */\n"
        " const [appBannerOn,setAppBannerOn]=useState(true);\n"
        " useEffect(()=>{if(!backendReady||!supabase)return;let alive=true;const read=()=>{void supabase!.from('saree_app_config').select('value').eq('key','app_banner_enabled').then(({data}:any)=>{if(!alive)return;const row=Array.isArray(data)?data[0]:null;setAppBannerOn(!row||String(row.value)==='1'||row.value===1||row.value===true);},()=>{});};read();window.addEventListener('saree3:statusbar-sync',read);return()=>{alive=false;window.removeEventListener('saree3:statusbar-sync',read);};},[backendReady]);\n"
        " const heroSlides=heroAds.filter(adLive).sort((a:any,b:any)=>(Date.parse(String((b&&b.starts_at)||''))||0)-"
        "(Date.parse(String((a&&a.starts_at)||''))||0));const showAppBanner=appBannerOn||heroSlides.length===0;"
        "const heroTotal=heroSlides.length+(showAppBanner?1:0);"
    )
    s = s.replace(old, new, 1)

    old2 = "const n=heroSlides.length+1;if(!heroSlides.length||Math.abs(dx)<45)return;"
    if old2 in s:
        s = s.replace(old2, "const n=heroTotal;if(!heroSlides.length||Math.abs(dx)<45)return;", 1)

    old3 = '<div className="saree-home-promo" data-hero-covered={'
    if old3 not in s:
        raise SystemExit('428: promo banner anchor missing in App.tsx')
    s = s.replace(old3, '<div className="saree-home-promo" style={showAppBanner?undefined:{display:\'none\'}} data-hero-covered={', 1)
    APP.write_text(s, encoding='utf-8')
    print('428: App.tsx -> app banner switch honoured on the home carousel')

a = ADS.read_text(encoding='utf-8')
if MARK in a:
    print('428: SareeAds already applied')
else:
    anchor = "  const toggleGlobal = async () => {"
    if anchor not in a:
        raise SystemExit('428: toggleGlobal anchor missing in SareeAds.tsx')
    add = (
        "  /* " + MARK + ": بانر التطبيق (بانر «أهلاً بك في سريع») — ظاهر/مخفي */\n"
        "  const [appBannerOn, setAppBannerOn] = useState(true);\n"
        "  useEffect(() => {\n"
        "    if (!db) return;\n"
        "    let live = true;\n"
        "    void db.from('saree_app_config').select('value').eq('key', 'app_banner_enabled').then(({ data }: any) => {\n"
        "      if (!live) return;\n"
        "      const row = Array.isArray(data) ? data[0] : null;\n"
        "      setAppBannerOn(!row || String(row.value) === '1' || row.value === 1 || row.value === true);\n"
        "    }, () => {});\n"
        "    return () => { live = false; };\n"
        "  }, [db]);\n"
        "  const toggleAppBanner = async () => {\n"
        "    if (!db || busy) return;\n"
        "    setBusy(true);\n"
        "    setFormErr('');\n"
        "    setOkMsg('');\n"
        "    try {\n"
        "      const next = !appBannerOn;\n"
        "      const { error } = await db.from('saree_app_config').upsert({ key: 'app_banner_enabled', value: next ? '1' : '0', updated_at: new Date().toISOString() }, { onConflict: 'key' });\n"
        "      if (error) throw error;\n"
        "      setAppBannerOn(next);\n"
        "      setOkMsg(next ? 'بانر التطبيق ظاهر تاني في الرئيسية ✓' : 'بانر التطبيق اتخفي من الرئيسية ✓');\n"
        "    } catch (e) {\n"
        "      setFormErr('تعذر تغيير بانر التطبيق: ' + arErr(e, 'ads'));\n"
        "    } finally {\n"
        "      setBusy(false);\n"
        "    }\n"
        "  };\n\n"
    )
    a = a.replace(anchor, add + anchor, 1)

    jsx_anchor = ("      <section className=\"panel form-panel\">\n"
                  "        <h2>{form.id ? 'تعديل إعلان' : 'إعلان جديد'}</h2>")
    if jsx_anchor not in a:
        raise SystemExit('428: ads form section anchor missing in SareeAds.tsx')
    panel = (
        "      <section className=\"panel form-panel\">\n"
        "        <div className=\"saree-ads-head\">\n"
        "          <div>\n"
        "            <h2>بانر التطبيق</h2>\n"
        "            <small className=\"muted\">{appBannerOn ? 'بانر «أهلاً بك في سريع» ظاهر وبيلف مع إعلانات المتاجر في الرئيسية' : 'بانر التطبيق مخفي — بيلف مكانه إعلانات المتاجر بس'}</small>\n"
        "          </div>\n"
        "          <button\n"
        "            type=\"button\"\n"
        "            className={appBannerOn ? 'saree-switch on' : 'saree-switch'}\n"
        "            aria-pressed={appBannerOn}\n"
        "            aria-label={appBannerOn ? 'إخفاء بانر التطبيق' : 'إظهار بانر التطبيق'}\n"
        "            disabled={busy}\n"
        "            onClick={() => void toggleAppBanner()}\n"
        "          ><i /></button>\n"
        "        </div>\n"
        "      </section>\n\n"
    )
    a = a.replace(jsx_anchor, panel + jsx_anchor, 1)
    ADS.write_text(a, encoding='utf-8')
    print('428: SareeAds -> «بانر التطبيق» switch under «مفتاح الإعلانات»')
