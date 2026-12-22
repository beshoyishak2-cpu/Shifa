# 353: إصلاحات الفحص الشامل — أرقام عربية-هندية متسقة، أسماء أنواع المتاجر بالعربي، وتباين النصوص في الوضع الليلي
from pathlib import Path
APP=Path('src/App.tsx'); CSS=Path('src/style.css'); ADS=Path('src/SareeAds.tsx')
s=APP.read_text(encoding='utf-8')
if 's3-inline-navy' in s:
    print('audit 353: already applied'); raise SystemExit(0)

# 1) الأرقام: الصفر يبقى عربي-هندي زي باقي الأرقام
old="const arNum=(v:any)=>{const t=arDig(v);if(/^-?0+(\\.0+)?$/.test(t))return '0';"
new="const arNum=(v:any)=>{const t=arDig(v);if(/^-?0+(\\.0+)?$/.test(t))return '\\u0660';"
assert s.count(old)==1, 'arNum anchor'
s=s.replace(old,new)
old2="const money=(n:number)=>`${n===0?'0':n.toLocaleString('ar-EG')} ج.م`;"
new2="const money=(n:number)=>`${n===0?'\\u0660':n.toLocaleString('ar-EG')} ج.م`;"
assert s.count(old2)==1, 'money anchor'
s=s.replace(old2,new2)

# 2) حالة التسوية عند الكابتن: لون من كلاس بدل لون ثابت (كان بيختفي في الوضع الليلي)
old3="<p style={{margin:0,fontWeight:700,color:'#064072'}}>{total>0?"
new3="<p className=\"s3-inline-navy\" style={{margin:0,fontWeight:700}}>{total>0?"
assert s.count(old3)==1, 'settle p anchor'
s=s.replace(old3,new3)
APP.write_text(s,encoding='utf-8')

# 3) أنواع المتاجر في اختيار إعلان الأدمن: عربي بدل مفتاح قاعدة البيانات
a=ADS.read_text(encoding='utf-8')
if 'STORE_TYPE_AR' not in a:
    olda="type AdRow = {"
    newa=("const STORE_TYPE_AR:Record<string,string>={restaurant:'مطعم',cafe:'كافيه',grocery:'سوبر ماركت',vegetables:'خضار وفاكهة',pharmacy:'صيدلية',home_kitchen:'أكل بيتي'};\n\n"
          "type AdRow = {")
    assert a.count(olda)==1, 'AdRow anchor'
    a=a.replace(olda,newa,1)
    oldb="{m.name}{m.service_type ? ` · ${m.service_type}` : ''}"
    newb="{m.name}{m.service_type ? ` · ${STORE_TYPE_AR[m.service_type] || m.service_type}` : ''}"
    assert a.count(oldb)==1, 'ads option anchor'
    a=a.replace(oldb,newb,1)
    ADS.write_text(a,encoding='utf-8')

# 4) CSS: تباين النصوص
c=CSS.read_text(encoding='utf-8')
if '.s3-inline-navy' not in c:
    c += """
/* 353: تباين النصوص — وضع فاتح وغامق */
.s3-inline-navy{color:#064072}
.app.dark .s3-inline-navy{color:#F5F7FA}
.s3-mo-head h1{color:#031D33}
.s3-mo-shop b{color:#031D33}
.app.dark .s3-mo-head h1,.app.dark .s3-mo-shop b{color:#F5F7FA}
.app.dark .s3-mo-tab{background:#0E2233;border-color:#1E3A52;color:#C7D0D9}
.app.dark .s3-mo-tab b{background:#12293C;color:#C7D0D9}
.app.dark .s3-mo-tab.on{background:#EF8843;border-color:#EF8843;color:#fff}
.app.dark .s3-mo-tab.on b{background:#064072;color:#fff}
.app.dark .s3-mo-empty,.app.dark .saree-empty-card{background:#0E2233;border-color:#1E3A52;color:#C7D0D9}
.app.dark .s3-mo-open{background:#123524;color:#8FE0A2}
.app.dark .s3-km{background:#12293C;color:#C7D0D9}
.app.dark .s3-trip-metrics>div{background:#12293C}
.app.dark .s3-trip-metrics small{color:#A5AEB7}
.app.dark .s3-trip-metrics b{color:#F5F7FA}
.app.dark .s3-ut b,.app.dark .s3city-title b,.app.dark .s3-rev-who b{color:#F5F7FA}
.app.dark .saree-ticket-head .status{color:#F5F7FA}
.app.dark .saree-report-list b{color:#F5F7FA}
.app.dark .saree-ad-main small span{color:#FF9A93}
.app.dark .s3-doc.ok button{color:#F5F7FA}
"""
    CSS.write_text(c,encoding='utf-8')
print('audit 353: done')
