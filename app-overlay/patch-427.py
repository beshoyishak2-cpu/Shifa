#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
427 — التلاتة اللي طلعوا من الفحص الشامل.

١) «تعديل اسم القسم» عند التاجر: كان بيستخدم prompt بتاع المتصفح. بقى خانة جوه الصفحة
   مع «حفظ» و«إلغاء» (ونفس الشكل لخانة «+ قسم جديد» اللي بقت فيها إلغاء كمان).
٢) زرار «جرّب تاني» في شاشة «الصفحة دي ما ظهرتش»: بقى بيعيد تركيب الشاشة فعلاً
   (contentKey + refreshTick + repaint) بدل ما يقفل الشاشة وترجع تظهر تاني.
٣) أول فتح: إذن الإشعارات كان بييجي ورا شاشة التعريف على طول. بقى بييجي بعد ما
   المستخدم يدخل الرئيسية (٨ ثواني بعد ما التعريف يخلص).
   Idempotent.
"""
import pathlib, sys

ROOT = pathlib.Path('.')
APP = ROOT / 'src' / 'App.tsx'
NOTIF = ROOT / 'src' / 'SareeNotifAsk.tsx'
MARK = 's3-fix-427'

s = APP.read_text(encoding='utf-8')

if MARK in s:
    print('427: App.tsx already applied')
else:
    # ١) state للإعادة التسمية
    old = "[newSectionName,setNewSectionName]=useState('')"
    if old not in s:
        raise SystemExit('427: anchor missing in App.tsx states')
    s = s.replace(old, old + ",[sectionRename,setSectionRename]=useState<{id:string;name:string}|null>(null),[sectionRenameName,setSectionRenameName]=useState('') /* " + MARK + " */", 1)

    # ٢) دالة التعديل: من prompt لخانة داخل الصفحة
    start = s.find('const renameStoreSection=async(')
    if start < 0:
        raise SystemExit('427: renameStoreSection not found')
    end_marker = 'finally{setSectionBusy(false)}};'
    end = s.find(end_marker, start)
    if end < 0:
        raise SystemExit('427: renameStoreSection end not found')
    end += len(end_marker)
    new_fn = (
        "const startRenameStoreSection=(sec:{id:string;name:string})=>{setSectionRename(sec);setSectionRenameName(sec.name||'');setNewSectionOpen(false);}; /* " + MARK + ": خانة داخل الصفحة بدل prompt المتصفح */\n"
        " const cancelRenameStoreSection=()=>{setSectionRename(null);setSectionRenameName('');};\n"
        " const commitRenameStoreSection=async()=>{const sec=sectionRename;if(!sec)return;const nm=sectionRenameName.trim();if(!nm){notify('اكتب اسم القسم');return}if(!supabase)return;if(nm===sec.name){cancelRenameStoreSection();return}setSectionBusy(true);try{const {error}=await supabase.from('categories').update({name_ar:nm}).eq('id',sec.id).eq('merchant_id',merchantIds[0]);if(error)throw error;await reloadSections();notify('تم تعديل اسم القسم');cancelRenameStoreSection()}catch(e){notifyE('تعذر تعديل القسم: '+sareeErr(e))}finally{setSectionBusy(false)}};"
    )
    s = s[:start] + new_fn + s[end:]

    # ٣) زرار القلم بيفتح الخانة
    old_pencil = "onClick={(e)=>{e.stopPropagation();void renameStoreSection(sec);}}"
    if old_pencil not in s:
        raise SystemExit('427: pencil button anchor missing')
    s = s.replace(old_pencil, "onClick={(e)=>{e.stopPropagation();startRenameStoreSection(sec);}}", 1)

    # ٤) فورم الأقسام: خانة إعادة التسمية + إلغاء
    js_start = s.find('{newSectionOpen?<div className="s3mm-newform">')
    js_end_marker = '>+ قسم جديد</button>}'
    js_end = s.find(js_end_marker, js_start) if js_start >= 0 else -1
    if js_start < 0 or js_end < 0:
        raise SystemExit('427: section form jsx anchor missing')
    js_end += len(js_end_marker)
    new_jsx = (
        '{sectionRename?<div className="s3mm-newform"><input value={sectionRenameName} onChange={e=>setSectionRenameName(e.target.value)} placeholder="اسم القسم الجديد" autoFocus/>'
        '<button type="button" className="primary" disabled={sectionBusy} onClick={()=>{void commitRenameStoreSection();}}>{sectionBusy?\'جاري الحفظ...\':\'حفظ\'}</button>'
        '<button type="button" className="outline" disabled={sectionBusy} onClick={cancelRenameStoreSection}>إلغاء</button></div>'
        ':newSectionOpen?<div className="s3mm-newform"><input value={newSectionName} onChange={e=>setNewSectionName(e.target.value)} placeholder="اسم القسم"/>'
        '<button type="button" className="primary" disabled={sectionBusy} onClick={()=>{void (async()=>{await addStoreSection();setNewSectionOpen(false);})();}}>{sectionBusy?\'جاري الحفظ...\':\'إضافة\'}</button>'
        '<button type="button" className="outline" disabled={sectionBusy} onClick={()=>{setNewSectionOpen(false);setNewSectionName(\'\');}}>إلغاء</button></div>'
        ':<button type="button" className="s3mm-new" onClick={()=>setNewSectionOpen(true)}>+ قسم جديد</button>}'
    )
    s = s[:js_start] + new_jsx + s[js_end:]

    # ٥) «جرّب تاني» في شاشة «الصفحة دي ما ظهرتش» بيعيد تركيب الشاشة فعلاً
    old_retry = "onClick={()=>{setEmptyTab(false);setRefreshTick(t=>t+1)}}"
    if old_retry not in s:
        raise SystemExit('427: empty-screen retry anchor missing')
    s = s.replace(old_retry, "onClick={()=>{setEmptyTab(false);healRef.current=0;setContentKey(k=>k+1);setRefreshTick(t=>t+1);try{sareeForceRepaint()}catch{/* */}}} /* " + MARK + " */", 1)

    APP.write_text(s, encoding='utf-8')
    print('427: App.tsx -> in-page section rename, working retry, cancel buttons')

# ٦) إذن الإشعارات بعد الرئيسية مش بعد التعريف
t = NOTIF.read_text(encoding='utf-8')
if 'HOME_DELAY_MS' in t:
    print('427: SareeNotifAsk already applied')
else:
    old_effect = """  useEffect(()=>{
    const on=()=>{ if(!asked()) setShow(true); };
    window.addEventListener('saree3:intro-done',on);
    return ()=>window.removeEventListener('saree3:intro-done',on);
  },[]);"""
    if old_effect not in t:
        raise SystemExit('427: notif ask effect anchor missing')
    new_effect = """  useEffect(()=>{
    /* %s: الإذن بييجي بعد ما المستخدم يدخل الرئيسية، مش ورا شاشة التعريف على طول */
    let timer:any=null;
    const arm=()=>{
      if(asked()) return;
      if(timer) clearTimeout(timer);
      timer=setTimeout(()=>{ if(!asked()) setShow(true); }, HOME_DELAY_MS);
    };
    window.addEventListener('saree3:intro-done',arm);
    let seen=false;
    try{ seen=localStorage.getItem('saree3:intro-done')==='1'; }catch{ /* المخزن مقفول */ }
    if(seen) arm();
    return ()=>{ window.removeEventListener('saree3:intro-done',arm); if(timer) clearTimeout(timer); };
  },[]);""" % MARK
    t = t.replace(old_effect, new_effect, 1)
    t = t.replace("const KEY='saree3:notif-asked';", "const KEY='saree3:notif-asked';\nconst HOME_DELAY_MS=8000;", 1)
    NOTIF.write_text(t, encoding='utf-8')
    print('427: SareeNotifAsk -> permission sheet 8s after the user reaches home')
