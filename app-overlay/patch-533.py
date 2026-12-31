#!/usr/bin/env python3
# 533: إشعار العجلة في جرس الإشعارات جوه التطبيق يفتح العجلة زي الإشعار على الموبايل.
# - قائمة الإشعارات بقت بتقرا link_to من السيرفر.
# - openNotif: لو الإشعار له link_to = 'carnival' بيفتح شاشة العجلة، ولو مفيش بيروح زي الأول.
# - ضغطة الإشعار على الموبايل: لو البيانات وصلت من غير link_to وفيه notification_id،
#   بنقرا الصف ونوجّه بنفس الطريقة.
# إضافة بس: مسار الطلبات والشكاوى زي ما هو.
import pathlib
import sys

APP = pathlib.Path('src/App.tsx')
s = APP.read_text(encoding='utf-8')
orig = s

# 1) قائمة الإشعارات تقرا link_to
a1 = ".select('id,title,body,order_id,read_at,created_at')"
if a1 not in s:
    sys.exit('patch-533: notifications select anchor missing')
if "link_to" not in s.split(a1)[0][-200:]:
    s = s.replace(a1, ".select('id,title,body,order_id,read_at,created_at,link_to')", 1)

# 2) openNotif يوجّه على link_to
a2 = " const openNotif=(n:any)=>{\n   /* s3-ticket-notif-363: إشعار شكوى → مكان الشكاوى */\n   if(isTicketNotif(n)){setModal('');window.dispatchEvent(new Event('saree3:open-complaints'));return;}"
if a2 not in s:
    sys.exit('patch-533: openNotif anchor missing')
if "n?.link_to" not in s:
    b2 = a2 + "\n   /* 533: الإشعار اللي له رابط بيفتح نفس اللي الإشعار بيفتحه */\n   if(String((n&&n.link_to)||'')==='carnival'){setModal('');setCarnivalOpen(true);return;}"
    s = s.replace(a2, b2, 1)

# 3) ضغطة الإشعار على الموبايل: قراءة الصف لو link_to مش في البيانات
a3 = "if(data&&String(data.link_to||'')==='carnival'){setCarnivalOpen(true);return;}"
if a3 not in s:
    sys.exit('patch-533: push tap anchor missing')
if 'notification_id' not in s.split(a3)[0][-260:]:
    b3 = (a3 +
          "if(data&&data.notification_id&&!data.link_to&&supabase){void supabase.from('saree_notifications')"
          ".select('link_to').eq('id',String(data.notification_id)).maybeSingle()"
          ".then((r:any)=>{if(r&&r.data&&String(r.data.link_to||'')==='carnival')setCarnivalOpen(true)},()=>{})}")
    s = s.replace(a3, b3, 1)

if s == orig:
    print('patch-533: already applied')
else:
    APP.write_text(s, encoding='utf-8')
    print('patch-533: ok')
