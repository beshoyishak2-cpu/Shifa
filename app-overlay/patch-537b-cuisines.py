#!/usr/bin/env python3
"""537b — شريط الأقسام في صفحة «مطاعم» كان بيفضل فيه زرار «الكل» بس.

السبب: تحميل `saree_cuisines` كان بيتعمل مرة واحدة على السكات، ولو الطلب فشل (بداية
التطبيق قبل ما الشبكة تبقى جاهزة، أو نت ضعيف) مفيش أي إعادة محاولة — الشرط الوحيد
اللي بيعيد تشغيله هو تغيّر `stores.length` أو `signedInPhone`، والاتنين مش بيتغيروا
بعد أول تحميل، فالشريط بيفضل فاضي لحد ما التطبيق يتقفل ويتفتح تاني.

الإصلاح:
1. إعادة المحاولة 3 مرات (كل 1.5 ثانية) لتحميل الأقسام، وكذلك لأنواع الأكل بتاعة المتاجر.
2. ربط التحميل بـ`refreshTick` كمان، فأي «اسحب للتحديث» أو إعادة تحميل بترجّع الشريط.
"""

from pathlib import Path

APP = Path('src') / 'App.tsx'
text = APP.read_text(encoding='utf-8')


def rep(old, new):
    global text
    n = text.count(old)
    if n != 1:
        raise SystemExit(f'patch-537b: expected 1 match of {old[:80]!r}, found {n}')
    text = text.replace(old, new)


OLD_CUISINES = (
    "void supabase.from('saree_cuisines').select('key,name_ar,icon,sort_order,is_active')"
    ".eq('is_active',true).order('sort_order').then(({data}:any)=>{if(!live||!Array.isArray(data))return;"
    "setCuisines(data.map((r:any)=>({key:String(r.key),name:String(r.name_ar||''),"
    "icon:String(r.icon||'\\uD83C\\uDF7D'),sort:Number(r.sort_order||100)})))},()=>{});"
)

NEW_CUISINES = (
    "void (async()=>{for(let attempt=0;attempt<3;attempt++){"
    "const res:any=await supabase!.from('saree_cuisines')"
    ".select('key,name_ar,icon,sort_order,is_active').eq('is_active',true).order('sort_order');"
    "if(!live)return;"
    "if(Array.isArray(res?.data)&&res.data.length){"
    "setCuisines(res.data.map((r:any)=>({key:String(r.key),name:String(r.name_ar||''),"
    "icon:String(r.icon||'\\uD83C\\uDF7D'),sort:Number(r.sort_order||100)})));return}"
    "await new Promise(r=>setTimeout(r,1500))}})();"
)

OLD_STORE_CUISINES = (
    "void supabase.from('merchants').select('id,cuisines').then(({data}:any)=>"
    "{if(!live||!Array.isArray(data))return;const m:Record<string,string[]>={};"
    "data.forEach((r:any)=>{m[String(r.id)]=Array.isArray(r.cuisines)?r.cuisines.map(String):[]});"
    "setStoreCuisines(m)},()=>{});"
)

NEW_STORE_CUISINES = (
    "void (async()=>{for(let attempt=0;attempt<3;attempt++){"
    "const res:any=await supabase!.from('merchants').select('id,cuisines');"
    "if(!live)return;"
    "if(Array.isArray(res?.data)&&res.data.length){const m:Record<string,string[]>={};"
    "res.data.forEach((r:any)=>{m[String(r.id)]=Array.isArray(r.cuisines)?r.cuisines.map(String):[]});"
    "setStoreCuisines(m);return}"
    "await new Promise(r=>setTimeout(r,1500))}})();"
)

rep(OLD_CUISINES, NEW_CUISINES)
rep(OLD_STORE_CUISINES, NEW_STORE_CUISINES)

# إعادة التحميل مع «اسحب للتحديث» / أي refreshTick (اللينك ده فريد لنفس الـeffect)
rep(NEW_STORE_CUISINES + "return()=>{live=false}},[signedInPhone,stores.length]);",
    NEW_STORE_CUISINES + "return()=>{live=false}},[signedInPhone,stores.length,refreshTick]);")

APP.write_text(text, encoding='utf-8')
print('patch-537b: ok — cuisines row retries 3x and reloads with refreshTick')
