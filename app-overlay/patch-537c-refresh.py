#!/usr/bin/env python3
"""537c — السحب للتحديث يبقى بيعيد الطلب فعلاً في كل الشاشات.

(أ) الشاشات اللي كان السحب فيها صامت: الأطباء (العميل)، الروشتات (التاجر)،
    الشكاوى/الدعم (العميل والتاجر)، إعدادات/فلوس المتجر — بقت بتتسجّل على
    `saree:soft-refresh` عن طريق `pullTick` جديد في dependencies بتاعتها.
(ب) لو مفيش أي شاشة سجّلت تحميل، السحب مكانش بيعمل حاجة خالص. بقى فيه تسجيل
    دائم في App بيرفع pullTick + refreshTick، فالكتالوج بيترجع يتطلب دايمًا.
(ج) شيت اختيارات المنتج: لما التحميل يفشل كان بيدّي toast وبس والشيت مش بيفتح.
    بقى بيفتح بحالة خطأ وزرار «جرّب تاني» بيعيد نفس الطلب.
"""

from pathlib import Path

APP = Path('src') / 'App.tsx'
text = APP.read_text(encoding='utf-8')


def rep(old, new, n=1):
    global text
    found = text.count(old)
    if found != n:
        raise SystemExit(f'patch-537c: expected {n} match(es) of {old[:70]!r}, found {found}')
    text = text.replace(old, new)


# 1) عدّاد خاص بالسحب (مش بيتحرك مع تحديثات الريل تايم)
rep("const [refreshTick,setRefreshTick]=useState(0)",
    "const [refreshTick,setRefreshTick]=useState(0)\n"
    " const [pullTick,setPullTick]=useState(0)")

# 2) تسجيل دائم: أي سحب بيرفع العدّادين حتى لو الشاشة الحالية مش مسجّلة
rep(" useEffect(()=>{if(!backendReady||!supabase||!signedInPhone)return;return onSoftRefresh(()=>Promise.all([new Promise<boolean>(r=>{catalogWaiters.current.push(r);setRefreshTick(t=>t+1)})",
    " useEffect(()=>onSoftRefresh(()=>{setPullTick(t=>t+1);setRefreshTick(t=>t+1);return true}),[]);\n"
    " useEffect(()=>{if(!backendReady||!supabase||!signedInPhone)return;return onSoftRefresh(()=>Promise.all([new Promise<boolean>(r=>{catalogWaiters.current.push(r);setRefreshTick(t=>t+1)})")

# 3) الشاشات الناقصة: السحب يعيد تحميلها
rep("[doctorDirectoryCanLoad,currentUserId]",
    "[doctorDirectoryCanLoad,currentUserId,pullTick]")
rep("[(merchantStoreRows[0] as any)?.id,pharmacistVerifiedMerchantIds.join(','),currentUserId,role,tab]",
    "[(merchantStoreRows[0] as any)?.id,pharmacistVerifiedMerchantIds.join(','),currentUserId,role,tab,pullTick]")
rep("[currentUserId,role,signedInPhone]",
    "[currentUserId,role,signedInPhone,pullTick]")
rep("[backendReady,signedInPhone,merchantIds]",
    "[backendReady,signedInPhone,merchantIds,pullTick]")

# 4) شيت اختيارات المنتج: حالة خطأ + زرار «جرّب تاني»
rep("[optionLoading,setOptionLoading]=useState(false),",
    "[optionLoading,setOptionLoading]=useState(false),[optionError,setOptionError]=useState(''),")

rep("setItemNoteDraft('');setModal('product-options')}catch(e){notifyE('تعذر تحميل اختيارات المنتج: '+(e instanceof Error?e.message:'خطأ غير معروف'))}finally{setOptionLoading(false)}};",
    "setItemNoteDraft('');setOptionError('');setModal('product-options')}"
    "catch(e){const em='تعذر تحميل اختيارات المنتج: '+(e instanceof Error?e.message:'خطأ غير معروف');notifyE(em);"
    "setOptionProduct(p);setOptionGroups([]);setOptionSelections({});setOptionQty(1);setItemNoteDraft('');"
    "setOptionError(em);setModal('product-options')}finally{setOptionLoading(false)}};", 2)

rep("<p className=\"saree-item-desc\">{optionProduct.description}</p>{optionGroups.map(",
    "<p className=\"saree-item-desc\">{optionProduct.description}</p>"
    "{optionError?<div className=\"saree-item-sec\" role=\"alert\">"
    "<p className=\"muted\">{optionError}</p>"
    "<button type=\"button\" className=\"s2-btn lime\" onClick={()=>void openItemSheet(optionProduct)}>جرّب تاني</button>"
    "</div>:null}{optionGroups.map(")

APP.write_text(text, encoding='utf-8')
print('patch-537c: ok — pull refreshes the missing screens, global fallback, retry inside the product sheet')
