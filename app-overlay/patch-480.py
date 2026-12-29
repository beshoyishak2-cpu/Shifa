#!/usr/bin/env python3
# 480: توصيل لعبة الولاء «كرنفال سريع» في App.tsx.
# الكرت في الرئيسية (مكانه في التصميم، والحجم الصغير المعتمد)، شاشة اللعبة،
# وكوبون اللعبة في ملخص الطلب + تطبيقه على الطلب بعد الإنشاء.
import pathlib, sys

p = pathlib.Path('src/App.tsx')
s = p.read_text(encoding='utf-8')
orig = s

def once(old, new, label):
    global s
    n = s.count(old)
    if n != 1:
        raise SystemExit(f'patch-480: {label}: expected 1 match, found {n}')
    s = s.replace(old, new, 1)

# 1) الاستيراد
once(
    "import { RejectSheet, MerchantAlerts, EtaPicker, AvailabilityBanner, DocsBanner, CouponBox, CouponAdmin, sareeEtaAr } from './SareeFlow';",
    "import { RejectSheet, MerchantAlerts, EtaPicker, AvailabilityBanner, DocsBanner, CouponBox, CouponAdmin, sareeEtaAr } from './SareeFlow';\n"
    "import { SareeCarnivalCard, SareeCarnivalScreen, type LoyaltyCoupon } from './SareeCarnival';",
    'import'
)

# 2) خصم كوبون اللعبة كدالة (زي sareePayable) + حالة الشاشة والكوبون
once(
    "const sareePayable=(total:number,coupon:{discount:number}|null,storeCoupon:any,subtotal:number,payment:string)=>",
    "const loyaltyCut=(l:LoyaltyCoupon|null,sub:number,pay:string)=>!l||pay!=='الدفع عند الاستلام'?0:Math.min(l.kind==='percent'?Math.round(sub*l.value)/100:l.value,sub);\n"
    "const sareePayable=(total:number,coupon:{discount:number}|null,storeCoupon:any,subtotal:number,payment:string)=>",
    'loyaltyCut'
)

once(
    "const [cartReady,setCartReady]=useState(false);",
    "const [cartReady,setCartReady]=useState(false);\n"
    "const [carnivalOpen,setCarnivalOpen]=useState(false);const [loyaltyCoupon,setLoyaltyCoupon]=useState<LoyaltyCoupon|null>(null);\n"
    "useEffect(()=>{if(!backendReady||!supabase||!currentUserId||role!=='customer'){setLoyaltyCoupon(null);return}let live=true;void supabase.rpc('saree_loyalty_state').then(({data,error}:any)=>{if(!live)return;const c=data&&data.ok?data.coupon:null;setLoyaltyCoupon(!error&&c?c as LoyaltyCoupon:null)},()=>null);return()=>{live=false}},[currentUserId,tab,role,refreshTick]);",
    'state'
)

# 3) الكرت في الرئيسية + شاشة اللعبة (نفس مكان الكرت في التصميم: بعد البانر وقبل التصنيفات)
once(
    '<div className="section-title"><h2>التصنيفات</h2></div>',
    "{role==='customer'&&<SareeCarnivalCard onOpen={()=>{if(!currentUserId){requireLogin(()=>setCarnivalOpen(true));return}setCarnivalOpen(true)}}/>}"
    "{carnivalOpen&&<SareeCarnivalScreen onClose={()=>setCarnivalOpen(false)} onOrder={()=>{setCarnivalOpen(false);setTab('home')}} notify={notify}/>}"
    '<div className="section-title"><h2>التصنيفات</h2></div>',
    'home card'
)

# 4) سطر الخصم في ملخص الطلب (بعد خصم الكوبون اليدوي، وقبل الإكرامية)
once(
    "{coupon&&payment==='الدفع عند الاستلام'&&<div className=\"saree-sum-row\"><span>خصم كوبون</span><b>−{money(Math.min(coupon.discount,subtotal))}</b></div>}",
    "{coupon&&payment==='الدفع عند الاستلام'&&<div className=\"saree-sum-row\"><span>خصم كوبون</span><b>−{money(Math.min(coupon.discount,subtotal))}</b></div>}"
    "{!coupon&&loyaltyCoupon&&loyaltyCut(loyaltyCoupon,subtotal,payment)>0&&<div className=\"saree-sum-row\"><span>خصم كرنفال سريع</span><b>−{money(loyaltyCut(loyaltyCoupon,subtotal,payment))}</b></div>}",
    'summary row'
)

# 5) الإجمالي المعروض يستبعد خصم اللعبة (كل الأماكن اللي بتحسب الإجمالي)
s = s.replace(
    "sareePayable(total,coupon,storeCoupon,subtotal,payment)+tip",
    "sareePayable(total,coupon,storeCoupon,subtotal,payment)+tip-loyaltyCut(coupon?null:loyaltyCoupon,subtotal,payment)"
)
if s.count('loyaltyCut(coupon?null:loyaltyCoupon,subtotal,payment)') != 4:
    raise SystemExit('patch-480: totals: expected 4 replaced totals')

# 6) تطبيق الكوبون على الطلب بعد الإنشاء (قبل كوبون المتجر)
once(
    "if(data&&storeCoupon&&!payNeedsReceipt(payment)){",
    "if(data&&!coupon&&loyaltyCoupon&&!payNeedsReceipt(payment)){try{const {data:lc}=await supabase.rpc('saree_loyalty_apply_coupon',{p_order_id:String(data)});if(lc&&(lc as any).ok)notify('تم تطبيق كوبون كرنفال سريع: خصم '+money(Number((lc as any).discount||0)));else notify('كوبون كرنفال ما اتطبقش ('+String((lc as any)?.message||'جرّب تاني')+'). الطلب اتسجل بالسعر العادي')}catch{notify('كوبون كرنفال ما اتطبقش، الطلب اتسجل بالسعر العادي')}setLoyaltyCoupon(null)}\n"
    "if(data&&storeCoupon&&!payNeedsReceipt(payment)){",
    'apply coupon'
)

if s == orig:
    raise SystemExit('patch-480: nothing changed')
p.write_text(s, encoding='utf-8')
print('480: كرت كرنفال سريع في الرئيسية + شاشة اللعبة + كوبون اللعبة في ملخص الطلب')
