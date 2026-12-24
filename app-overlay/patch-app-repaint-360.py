# 360: الشاشات الفاضية بعد الرجوع من الخلفية — إصلاح جذري مش عرض
# 1) ندفة إعادة رسم بعد كل تنقل وبعد كل رجوع للتطبيق (الـWebView بيسيب سطح الرسم القديم)
# 2) مستمع resume/appStateChange من Capacitor (كان ناقص خالص؛ visibilitychange لوحدها مش بتوصل على أندرويد)
# 3) إعادة تركيب شجرة المحتوى (main) عند الرجوع بدل الاعتماد على إعادة تشغيل التطبيق
# 4) error boundary حوالين المحتوى بيرجع زرار «جرّب تاني» بدل شاشة فاضية
# 5) مراقب الصفحة الفاضية بقى يعيد التركيب مرة أوتوماتيك قبل ما يعرض الرسالة
from pathlib import Path

APP = Path('src/App.tsx')
CSS = Path('src/style.css')
s = APP.read_text(encoding='utf-8')
if 'sareeForceRepaint' in s:
    print('repaint 360: already applied')
    raise SystemExit(0)

HELPERS = r'''
/* 360: شاشات فاضية بعد الرجوع من الخلفية — الـWebView بيسيب سطح الرسم القديم من غير ما يرسم من جديد.
   بنجبر إعادة رسم خفيفة (من غير تغيير شكل) بعد كل تنقل وبعد كل رجوع للتطبيق. */
function sareeForceRepaint(){
  try{
    const app=document.querySelector('.app') as HTMLElement|null;
    if(!app)return;
    app.classList.remove('s3-repaint');
    void app.offsetHeight;
    app.classList.add('s3-repaint');
    window.requestAnimationFrame(()=>window.requestAnimationFrame(()=>{try{app.classList.remove('s3-repaint')}catch{/* */}}));
  }catch{/* */}
}
class SareeContentBoundary extends Component<{children:ReactNode;onRetry:()=>void},{failed:boolean}>{
  constructor(props:{children:ReactNode;onRetry:()=>void}){super(props);this.state={failed:false}}
  static getDerivedStateFromError(){return {failed:true}}
  componentDidCatch(err:unknown){try{console.error('saree-content-boundary',err)}catch{/* */}}
  render(){
    if(this.state.failed)return <section className="panel s3-stall" role="status"><b>تعذر عرض الشاشة</b><p className="muted">حصل خطأ في العرض. اضغط «جرّب تاني» — ولو فضلت فاضية اقفل التطبيق وافتحه تاني.</p><button className="primary" onClick={()=>{this.setState({failed:false});this.props.onRetry()}}>جرّب تاني</button></section>;
    return <>{this.props.children}</>;
  }
}
'''

anchor = "import type { ReactNode } from 'react';"
if anchor not in s:
    raise SystemExit('react type import anchor not found')
s = s.replace(anchor, anchor + '\n' + HELPERS, 1)

# حالة إضافية: مفتاح إعادة التركيب + عدّاد المحاولات
old_state = "const [refreshTick,setRefreshTick]=useState(0);"
if old_state not in s:
    raise SystemExit('refreshTick anchor not found')
s = s.replace(old_state, old_state + "const [contentKey,setContentKey]=useState(0);const healRef=useRef(0);", 1)

# main: مفتاح + boundary
if '<main>' not in s:
    raise SystemExit('main open tag not found')
s = s.replace('<main>', '<main key={contentKey}><SareeContentBoundary onRetry={()=>{healRef.current=0;setContentKey(k=>k+1);sareeForceRepaint()}}>', 1)
if s.count('</main>') != 1:
    raise SystemExit('main close tag not unique')
s = s.replace('</main>', '</SareeContentBoundary></main>', 1)

# مراقب الصفحة الفاضية: إعادة تركيب أوتوماتيك مرة قبل الرسالة
OLD_WATCH = "useEffect(()=>{setEmptyTab(false);const t=window.setTimeout(()=>{const m=document.querySelector('main');const n=m?[...m.children].filter((el)=>el.getBoundingClientRect().height>4).length:1;setEmptyTab(!!m&&n===0);},1500);return()=>window.clearTimeout(t);},[tab,role,refreshTick]);"
if OLD_WATCH not in s:
    raise SystemExit('stall watchdog anchor not found')
NEW_WATCH = ("useEffect(()=>{setEmptyTab(false);let t2=0;const t1=window.setTimeout(()=>{const m=document.querySelector('main');"
             "const n=m?[...m.children].filter((el)=>el.getBoundingClientRect().height>4).length:1;"
             "if(m&&n===0&&healRef.current<2){healRef.current+=1;setContentKey(k=>k+1);sareeForceRepaint();"
             "t2=window.setTimeout(()=>{const m2=document.querySelector('main');const n2=m2?[...m2.children].filter((el)=>el.getBoundingClientRect().height>4).length:1;setEmptyTab(!!m2&&n2===0);},1600);}"
             "else setEmptyTab(!!m&&n===0);},1200);return()=>{window.clearTimeout(t1);window.clearTimeout(t2);};},[tab,role,refreshTick,contentKey]);\n"
             " useEffect(()=>{healRef.current=0;sareeForceRepaint();const t=window.setTimeout(sareeForceRepaint,220);return()=>window.clearTimeout(t);},[tab,role]);\n"
             " useEffect(()=>{const heal=()=>{sareeForceRepaint();setContentKey(k=>k+1);setRefreshTick(t=>t+1);window.setTimeout(sareeForceRepaint,240);};"
             "let sub:{remove:()=>Promise<void>}|undefined;let dead=false;"
             "if(isNativeApp()){try{void CapacitorApp.addListener('appStateChange',(st:any)=>{if(st&&st.isActive&&!dead)heal()}).then((h:any)=>{if(dead)void h.remove();else sub=h})}catch{/* */}}"
             "const onVis=()=>{if(document.visibilityState==='visible')heal()};"
             "document.addEventListener('visibilitychange',onVis);"
             "return()=>{dead=true;document.removeEventListener('visibilitychange',onVis);if(sub)void sub.remove();};},[]);")
s = s.replace(OLD_WATCH, NEW_WATCH, 1)
APP.write_text(s, encoding='utf-8')

css = CSS.read_text(encoding='utf-8')
if 's3-repaint' not in css:
    css = css.rstrip('\n') + '\n\n/* 360: ندفة إعادة رسم بعد الرجوع من الخلفية — مش بتغيّر شكل حاجة */\n.app.s3-repaint main{will-change:transform;opacity:.999}\n'
    CSS.write_text(css, encoding='utf-8')
print('repaint 360: applied')
