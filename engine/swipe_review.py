"""Swipe review page: right = A-roll, left = B-roll, down = skip, up = previous card.

Every candidate range of a video is its own card (V01-1, V01-2…); photos are one card each.

Run from the repository root:  python3 -m engine.swipe_review projects/<project_id>
"""
import json,sys
from pathlib import Path
M=Path(sys.argv[1])/'project-output/stage0d_master_review'
plan=json.loads((M/'selection_plan.json').read_text())
TN={'RECOMMEND':'推薦','OPTIONAL':'可選','UNCERTAIN':'待確認','SKIP':'建議略過'}
items=[]
for s in plan['sources']:
    l=s['label'];photo=s['media_type']=='photo'
    base={'src':f'previews/photos/{l}.jpg' if photo else f'previews/{l}.mp4','photo':photo,'tier':TN[s['tier']]}
    segs=[c for c in plan['candidates'] if c['label']==l]
    if photo or not segs:
        items.append({**base,'l':l,'title':l,'note':s['note'],'range':None});continue
    for k,c in enumerate(segs,1):
        items.append({**base,'l':c['candidate_id'],'title':f"{l} 第 {k}/{len(segs)} 段　{c['start']:g}–{c['end']:g}s",'note':c['reason'],'range':[c['start'],c['end']]})
page=r'''<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>滑片選片</title>
<style>
html,body{margin:0;height:100%;overflow:hidden;overscroll-behavior:none;background:#111;color:#eee;font-family:-apple-system,sans-serif}
#app{display:flex;flex-direction:column;height:100%}header,footer{padding:8px 14px;line-height:1.6}
#stage{flex:1;min-height:0;display:flex;align-items:center;justify-content:center;position:relative;touch-action:none;cursor:grab}
#card{width:100%;height:100%;transition:transform .15s}#card video,#card img{width:100%;height:100%;object-fit:contain;pointer-events:none}
#flash{position:absolute;font-size:56px;font-weight:700;pointer-events:none;text-shadow:0 2px 12px #000}
button{font-size:15px;padding:8px 14px;margin:3px;border-radius:8px;border:0;background:#333;color:#eee;cursor:pointer}
button.on{background:#2e7d32}a{color:#8cf}textarea{width:100%;height:55vh}#end{display:none;padding:14px;overflow:auto;height:100%;box-sizing:border-box}
</style>
<div id="app"><header id="info"></header><div id="stage"><div id="card"></div><div id="flash"></div></div>
<footer>
<button data-a="B">← B-roll</button><button data-a="A">A-roll →</button><button data-a="X">↓ 不要</button><button data-a="P">↑ 上一個</button>
<button id="snd">開聲音</button><button id="done">結束並匯出</button> <a href="master_review.html">清單版</a></footer></div>
<div id="end"><h2>匯出</h2><p>複製下面文字貼回對話，並寫「確認選片」。沒標的照 AI 建議。</p><textarea id="o"></textarea><br><button id="copy">複製</button><button id="back">回去繼續</button><button id="reset">全部清掉</button></div>
<script>
const ITEMS=__DATA__, KEY='seg-__REV__', NAME={A:'A-roll',B:'B-roll',X:'不要'};
let marks={},i=0,muted=true,lock=false;
try{const s=JSON.parse(localStorage.getItem(KEY));if(s){marks=s.marks||{};i=Math.min(s.i||0,ITEMS.length-1)}}catch(e){}
const $=id=>document.getElementById(id);
function save(){try{localStorage.setItem(KEY,JSON.stringify({marks,i}))}catch(e){}}
function show(){const it=ITEMS[i];
 $('info').textContent=`${i+1}/${ITEMS.length}　${it.title}　AI：${it.tier}　我的：${NAME[marks[it.l]]||'未標'}${it.note?'　｜'+it.note:''}`;
 const c=$('card');c.innerHTML='';c.style.transform='';
 const m=document.createElement(it.photo?'img':'video');m.src=it.src;
 if(!it.photo){m.autoplay=true;m.loop=true;m.muted=muted;m.playsInline=true;
  if(it.range){const[a,b]=it.range;m.onloadedmetadata=()=>{m.currentTime=a};m.ontimeupdate=()=>{if(m.currentTime>=b||m.currentTime<a-0.5)m.currentTime=a}}}
 c.appendChild(m);
 document.querySelectorAll('[data-a]').forEach(b=>b.classList.toggle('on',b.dataset.a===marks[it.l]));save()}
function act(a){if(lock||$('end').style.display==='block')return;lock=true;
 const move={A:'translateX(40%)',B:'translateX(-40%)',X:'translateY(30%)',P:'translateY(-30%)'}[a];
 $('card').style.transform=move;$('flash').textContent=a==='P'?'上一個':NAME[a];
 if(a!=='P')marks[ITEMS[i].l]=a;
 setTimeout(()=>{$('flash').textContent='';lock=false;
  if(a==='P'){i=Math.max(0,i-1);show()}else if(i<ITEMS.length-1){i++;show()}else{show();finish()}},220)}
function finish(){const v=$('card').querySelector('video');if(v)v.pause();
 const r=ITEMS.filter(t=>marks[t.l]).map(t=>`${t.l}: ${NAME[marks[t.l]]}`);
 $('o').value=`選片計畫 rev1（已標 ${r.length}/${ITEMS.length}，其餘照建議）\n`+r.join('\n');$('app').style.display='none';$('end').style.display='block'}
document.querySelectorAll('[data-a]').forEach(b=>b.onclick=()=>act(b.dataset.a));
$('done').onclick=finish;
$('back').onclick=()=>{$('end').style.display='none';$('app').style.display='flex';show()};
$('copy').onclick=()=>{$('o').select();document.execCommand('copy');$('copy').textContent='已複製'};
$('reset').onclick=()=>{if(confirm('清掉所有標記？')){marks={};i=0;save();$('back').onclick()}};
$('snd').onclick=()=>{muted=!muted;$('snd').textContent=muted?'開聲音':'關聲音';const v=$('card').querySelector('video');if(v){v.muted=muted;v.play()}};
addEventListener('keydown',e=>{const a={ArrowRight:'A',ArrowLeft:'B',ArrowDown:'X',ArrowUp:'P'}[e.key];if(a&&$('end').style.display!=='block'){e.preventDefault();if(!e.repeat)act(a)}});
let p=null;const st=$('stage');
st.addEventListener('pointerdown',e=>{p=[e.clientX,e.clientY];st.setPointerCapture(e.pointerId)});
st.addEventListener('pointermove',e=>{if(p)$('card').style.transform=`translate(${e.clientX-p[0]}px,${e.clientY-p[1]}px)`});
st.addEventListener('pointerup',e=>{if(!p)return;const x=e.clientX-p[0],y=e.clientY-p[1];p=null;
 if(Math.max(Math.abs(x),Math.abs(y))<60){$('card').style.transform='';const v=$('card').querySelector('video');if(v)v.paused?v.play():v.pause();return}
 act(Math.abs(x)>Math.abs(y)?(x>0?'A':'B'):(y>0?'X':'P'))});
st.addEventListener('pointercancel',()=>{p=null;$('card').style.transform=''});
// trackpad two-finger swipe (macOS natural scrolling: fingers right => deltaX<0); one action per gesture
let wx=0,wy=0,fired=false,timer;
addEventListener('wheel',e=>{if($('end').style.display==='block')return;e.preventDefault();clearTimeout(timer);timer=setTimeout(()=>{wx=wy=0;fired=false},180);
 if(fired)return;wx+=e.deltaX;wy+=e.deltaY;if(Math.max(Math.abs(wx),Math.abs(wy))<80)return;fired=true;
 act(Math.abs(wx)>Math.abs(wy)?(wx<0?'A':'B'):(wy<0?'X':'P'))},{passive:false});
show();
</script>'''
page=page.replace('__DATA__',json.dumps(items,ensure_ascii=False).replace('</','<\\/')).replace('__REV__',plan['created_at'])
(M/'quick_review.html').write_text(page)
p=M/'master_review.html';s=p.read_text()
if 'quick_review.html' not in s:p.write_text(s.replace('<h1>Gate A 選片</h1>','<h1>Gate A 選片</h1><p><a href="quick_review.html">👉 滑片版</a></p>'))
print(len(items))
