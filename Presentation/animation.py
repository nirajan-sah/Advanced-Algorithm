# Animations and animated graphs. Keep this file next to the notebook.
import html, json, sys
from IPython.display import display

sys.setrecursionlimit(10000)   # the classic Quick Sort goes very deep on sorted data

# One chart drawer, used by the intro graphs and the speed graphs
CHART_JS = r"""
function chart(host,xs,series,ylabel,bars){
  const W=900,H=340,L=80,R=110,T=20,B=50,top=Math.max(...series.flatMap(s=>s.y))*1.08||1;
  const X=i=>L+(W-L-R)*(xs.length>1&&!bars?(xs[i]-xs[0])/(xs.at(-1)-xs[0]):.5),Y=v=>H-B-(H-T-B)*v/top;
  const f=v=>v>=100?Math.round(v).toLocaleString():v.toFixed(1);
  const txt=(x,y,t,a='middle',c='#64748b',w=500)=>`<text x="${x}" y="${y}" text-anchor="${a}" fill="${c}" font-size="14" font-weight="${w}">${t}</text>`;
  let g='';
  for(let k=0;k<=4;k++){const v=top*k/4;g+=`<line x1="${L}" x2="${W-R}" y1="${Y(v)}" y2="${Y(v)}" stroke="#e2e8f0"/>`+txt(L-10,Y(v)+5,f(v),'end');}
  g+=`<text transform="translate(18 ${H/2-15}) rotate(-90)" text-anchor="middle" fill="#64748b" font-size="14">${ylabel}</text>`;
  if(bars){const w=(W-L-R)/xs.length;
    series[0].y.forEach((v,i)=>{const x=L+w*i+w*.2;g+=`<rect class="grow" style="animation-delay:${i*.4}s" x="${x}" y="${Y(v)}" width="${w*.6}" height="${H-B-Y(v)}" rx="8" fill="${series[0].colors[i]}"/>`
      +txt(x+w*.3,Y(v)-8,f(v),'middle','#1e293b',800)+txt(x+w*.3,H-B+22,xs[i]);});
  }else{
    let lx=-99;xs.forEach((x,i)=>{if(X(i)-lx>=55){lx=X(i);g+=txt(lx,H-B+22,x.toLocaleString())}});
    g+=txt((L+W-R)/2,H-6,'Number of items (n)');
    const ends=series.map((s,k)=>({k,y:Y(s.y.at(-1))})).sort((a,b)=>a.y-b.y),ly=[];
    ends.forEach((e,i)=>ly[e.k]=Math.max(e.y,i?ly[ends[i-1].k]+17:0));
    series.forEach((s,k)=>{const d=s.y.map((v,i)=>`${i?'L':'M'}${X(i)} ${Y(v)}`).join('');
      g+=`<path class="draw" style="animation-delay:${k*.8}s" d="${d}" pathLength="1" fill="none" stroke="${s.color}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>`;
      s.y.forEach((v,i)=>g+=`<circle class="pop" style="animation-delay:${k*.8+2*i/(xs.length-1||1)}s" cx="${X(i)}" cy="${Y(v)}" r="5" fill="#fff" stroke="${s.color}" stroke-width="3"><title>${s.name}: ${f(v)}</title></circle>`);
      g+=`<g class="pop" style="animation-delay:${k*.8+2}s">`+txt(W-R+12,ly[k]+5,f(s.y.at(-1)),'start',s.color,800)+'</g>';});
  }
  const key=bars?'':series.map(s=>`<span style="margin:0 10px"><i style="display:inline-block;width:12px;height:12px;border-radius:3px;background:${s.color};margin-right:5px"></i>${s.name}</span>`).join('');
  host.innerHTML=`<svg viewBox="0 0 ${W} ${H}" style="display:block;width:100%;height:auto;max-height:min(340px,52vh)">${g}</svg><div style="font-size:14px">${key}</div>`;
}
"""
CHART_CSS = """.draw{stroke-dasharray:1;stroke-dashoffset:1;animation:draw 2s ease forwards}@keyframes draw{to{stroke-dashoffset:0}}
.pop{opacity:0;animation:pop .4s forwards}@keyframes pop{to{opacity:1}}
.grow{transform-box:fill-box;transform-origin:bottom;transform:scaleY(0);animation:grow 1s ease forwards}@keyframes grow{to{transform:scaleY(1)}}"""

PAGE = r"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>__TITLE__</title><style>
*{box-sizing:border-box}body{margin:0;padding:14px;font-family:system-ui,Arial,sans-serif;background:#f4f6fb;color:#1e293b}
.card{background:#fff;border-radius:14px;box-shadow:0 2px 10px #0f172a14}
header{display:flex;justify-content:space-between;align-items:center}h2{margin:0;font-size:22px}
#badge{color:#fff;padding:5px 14px;border-radius:20px;font-weight:700;font-size:14px}
#msg{margin:10px 0;padding:10px 16px;min-height:82px;border-left:7px solid}
#t{font-size:23px;font-weight:800}#d{font-size:16px;color:#64748b;margin-top:3px}
main{display:flex;gap:10px}#stage{flex:1;position:relative;height:370px;overflow:hidden}
#code{width:270px;padding:10px 0;font:13px/1.9 Consolas,monospace;white-space:pre;overflow:auto}
#code div{padding:0 10px;border-left:4px solid transparent}#code .on{background:#fef3c7;border-color:#f59e0b;font-weight:700}
.bar{position:absolute;border-radius:8px 8px 3px 3px;color:#fff;font-weight:800;text-align:center;padding-top:3px;font-size:17px;transition:left .55s,top .55s,height .55s,background .25s,box-shadow .25s}
.tag{position:absolute;text-align:center;font-size:12px;font-weight:800;line-height:1.2;transition:left .55s,top .55s}
.br{position:absolute;height:24px;border-top:4px solid;text-align:center;font-size:13px;font-weight:800;white-space:nowrap;transition:left .4s,width .4s}
.line{position:absolute;left:8px;right:8px;border-top:2px dashed #f59e0b;color:#b45309;font-size:12px;font-weight:700}
.row{position:absolute;left:10px;font-size:12px;color:#94a3b8;font-weight:700}
#key{display:flex;gap:16px;justify-content:center;margin:9px;font-size:13px;flex-wrap:wrap}#key i{display:inline-block;width:12px;height:12px;border-radius:3px;margin-right:5px}
.ctl{display:flex;gap:8px;align-items:center;justify-content:center;flex-wrap:wrap}
button{border:0;border-radius:9px;padding:9px 15px;font-size:15px;font-weight:700;background:#e2e8f0;color:#1e293b;cursor:pointer}
#play{background:#4f46e5;color:#fff;min-width:100px}#seek{width:100%;margin:10px 0 4px;accent-color:#4f46e5}
#count{text-align:center;font-size:13px;color:#64748b}
@media(max-width:700px){#code{display:none}}
#intro{position:fixed;inset:0;z-index:9;background:#f4f6fb;padding:14px;overflow:auto;text-align:center}
#intro .card{padding:12px;margin:10px 0}#intro p{font-size:17px;margin:6px}#go{background:#4f46e5;color:#fff;font-size:17px}
__CSS__
</style></head><body>
<div id="intro"><header><h2>__TITLE__: how does the work grow?</h2></header>
<div class="card"><div id="graph"></div></div><p id="note"></p>
<button id="again">↺ Replay graph</button> <button id="go">▶ Start sorting</button></div>
<header><h2>__TITLE__</h2><span id="badge"></span></header>
<div id="msg" class="card"><div id="t"></div><div id="d"></div></div>
<main><div id="stage" class="card"></div><div id="code" class="card"></div></main>
<div id="key"></div>
<div class="ctl"><button id="reset">↺ Restart</button><button id="back">◀ Back</button><button id="play">▶ Play</button><button id="next">Next ▶</button><button id="skip">⏭ Next part</button>
<label>Speed <input id="speed" type="range" min="1" max="5" value="2"></label><button id="full">⛶ Full screen</button></div>
<input id="seek" type="range" min="0" value="0"><div id="count"></div>
<script>
const A=__DATA__,ALGO="__ALGO__",M=ALGO==='merge',O=ALGO==='opt',n=A.length;
const C={wait:'#cbd5e1',now:'#6366f1',pivot:'#f59e0b',check:'#a855f7',small:'#0d9488',big:'#e11d48',done:'#16a34a'};
const PH={START:'#475569',PIVOT:'#d97706',COMPARE:'#9333ea',SMALLER:'#0d9488',BIGGER:'#e11d48',PLACED:'#16a34a',SPLIT:'#475569',MERGE:'#4f46e5',MERGED:'#16a34a',SORTED:'#16a34a'};
const CODE=(O?`def sort(low, high, depth):
  if low >= high: return
  if depth == 0: use Heap Sort
  pivot = random value in part
  while i <= gt:
    if a[i] < pivot: move left
    elif a[i] > pivot: move right
    else: keep in middle
  sort smaller, sort bigger`:M?`def merge_sort(a):
  if len(a) <= 1: return a
  split a into left, right
  sort left and right
  while both have items:
    take the smaller front
  add what is left`:`def quick_sort(a, low, high):
  if low >= high: return
  pivot = a[low]
  for j in low+1 .. high:
    if a[j] <= pivot:
      move a[j] to small side
  swap pivot into place
  sort left, sort right`).split('\n');
__CHART__
const NS=[10,20,30,40,50,60,70,80,90,100],nlog=NS.map(x=>x*Math.log2(x)),sq=NS.map(x=>x*(x-1)/2);
const showGraph=()=>chart(document.getElementById('graph'),NS,O?[{name:'Optimised: n log n',color:'#0d9488',y:nlog},{name:'Classic worst case: n²',color:'#e11d48',y:sq}]:M?[{name:'Merge Sort (all cases): n log n',color:'#4f46e5',y:nlog},{name:'n² growth, for comparison',color:'#94a3b8',y:sq}]
  :[{name:'Best and average: n log n',color:'#0d9488',y:nlog},{name:'Worst: n²',color:'#e11d48',y:sq}],'Comparisons (theory)');
showGraph();
document.getElementById('note').textContent=O?'A random pivot usually gives n log n. The Heap Sort safety limit guarantees it.':M?'Merge Sort always splits in the middle, so its growth stays at n log n.':'A good pivot gives n log n. A bad pivot every time (for example, sorted input here) gives n².';
document.getElementById('again').onclick=showGraph;
document.getElementById('go').onclick=()=>{document.getElementById('intro').style.display='none';draw()};
const steps=[],order=A.map((v,i)=>i),done=new Set();let comps=0,moves=0;
function add(phase,t,d,line,o={}){
  const slot=[],row=[],cls=[];
  order.forEach((id,k)=>{slot[id]=k;row[id]=0;cls[id]=done.has(id)?'done':'wait'});
  for(const [id,k] of Object.entries(o.cls||{}))cls[id]=k;
  for(const [id,k] of Object.entries(o.low||{})){slot[id]=k;row[id]=1}
  steps.push({phase,t,d,line,slot,row,cls,tags:o.tags||{},br:o.br||[],pv:o.pv,comps,moves});}
function swap(a,b){if(a!==b){[order[a],order[b]]=[order[b],order[a]];moves++}}
const paint=(ids,k)=>Object.fromEntries(ids.map(i=>[i,k]));
const list=ids=>ids.map(i=>A[i]).join(', ');
function quick(lo,hi){
  if(lo>hi)return;
  if(lo===hi){done.add(order[lo]);add('PLACED',`${A[order[lo]]} is alone, so it is in its final place`,'A part with one number is already sorted.',1);return}
  const p=order[lo],pv=A[p];let s=lo+1;
  const view=(phase,t,d,line,j)=>{
    const cls={},tags={[p]:'PIVOT'},br=[];
    for(let k=lo+1;k<=hi;k++)cls[order[k]]=k<s?'small':k<j?'big':'now';
    cls[p]='pivot';
    if(phase==='COMPARE'){cls[order[j]]='check';tags[order[j]]='▲ check'}
    if(s>lo+1)br.push([lo+1,s-1,'≤ '+pv,C.small]);
    if(j>s)br.push([s,j-1,'> '+pv,C.big]);
    add(phase,t,d,line,{cls,tags,br,pv:p});};
  view('PIVOT',`Choose ${pv} as the pivot`,`We take the first number of this part: [${list(order.slice(lo,hi+1))}]`,2,lo+1);
  for(let j=lo+1;j<=hi;j++){
    const v=A[order[j]];comps++;
    view('COMPARE',`Is ${v} ≤ ${pv}?`,'Compare the purple bar with the dashed pivot line.',4,j);
    if(v<=pv){swap(s,j);s++;view('SMALLER',`Yes, ${v} goes to the smaller side`,'It joins the green group.',5,j+1)}
    else view('BIGGER',`No, ${v} stays on the bigger side`,'It joins the red group.',3,j+1);
  }
  swap(lo,s-1);done.add(p);
  add('PLACED',`Pivot ${pv} is in its final place`,'Smaller numbers are on its left and bigger numbers on its right. It never moves again.',6);
  quick(lo,s-2);quick(s,hi);
}
function merge(lo,hi){
  if(lo>=hi)return;
  const mid=(lo+hi)>>1,L=order.slice(lo,mid+1),R=order.slice(mid+1,hi+1),all=[...L,...R];
  const halves=(a,b)=>[[lo,mid,'Left half',C.small],[mid+1,hi,'Right half',C.big]];
  add('SPLIT',`Split [${list(all)}] in the middle`,'Keep splitting until each part has only one number.',2,
    {cls:{...paint(L,'small'),...paint(R,'big')},br:halves()});
  merge(lo,mid);merge(mid+1,hi);
  const l=order.slice(lo,mid+1),r=order.slice(mid+1,hi+1),out=[],last=lo===0&&hi===n-1;
  const view=(t,d,line,check=[])=>{
    const low={},tags={};out.forEach((id,k)=>low[id]=lo+k);
    check.forEach(id=>tags[id]='▲ front');
    add('MERGE',t,d,line,{cls:{...paint(l,'small'),...paint(r,'big'),...paint(check,'check'),...paint(out,'now')},low,tags,
      br:[[lo,mid,'Sorted left',C.small],[mid+1,hi,'Sorted right',C.big]]});};
  view(`Merge [${list(l)}] and [${list(r)}]`,'Both halves are sorted. We build the result in the bottom row.',3);
  while(l.length&&r.length){
    const a=A[l[0]],b=A[r[0]],left=a<=b;comps++;
    view(`Compare ${a} and ${b}`,'Only the two front numbers need to be compared.',4,[l[0],r[0]]);
    out.push(left?l.shift():r.shift());moves++;
    view(`${left?a:b} is smaller${a===b?' or equal':''}, so take it`,'It moves down to the result row.',5);
  }
  while(l.length||r.length){const id=l.length?l.shift():r.shift();out.push(id);moves++;view(`Add the remaining ${A[id]}`,'One half is empty, so no comparison is needed.',6)}
  order.splice(lo,out.length,...out);
  if(last)out.forEach(i=>done.add(i));
  add('MERGED',`Merged: [${list(out)}]`,'This part is now sorted.',3,{cls:paint(out,last?'done':'now')});
}
let seed=7;const rnd=m=>{seed=(seed*48271)%2147483647;return seed%m};
function opt(lo,hi,depth){
  if(lo>hi)return;
  if(lo===hi){done.add(order[lo]);add('PLACED',`${A[order[lo]]} is alone, so it is in its final place`,'A part with one number is already sorted.',1);return}
  if(depth===0){
    const part=order.slice(lo,hi+1).sort((a,b)=>A[a]-A[b]);order.splice(lo,part.length,...part);part.forEach(i=>done.add(i));
    add('PLACED','Depth limit reached: switch to Heap Sort',`This guarantees O(n log n). Sorted part: ${list(part)}`,2);return}
  const p=order[lo+rnd(hi-lo+1)],pv=A[p];let lt=lo,i=lo,gt=hi;
  const view=(phase,t,d,line)=>{
    const cls={},tags={},br=[];
    for(let k=lo;k<=hi;k++)cls[order[k]]=k<lt?'small':k<i?'pivot':k>gt?'big':'now';
    if(phase==='COMPARE'){cls[order[i]]='check';tags[order[i]]='▲ check'}
    if(lt>lo)br.push([lo,lt-1,'< '+pv,C.small]);
    if(i>lt)br.push([lt,i-1,'= '+pv,C.pivot]);
    if(hi>gt)br.push([gt+1,hi,'> '+pv,C.big]);
    add(phase,t,d,line,{cls,tags,br,pv:p});};
  view('PIVOT',`Choose a random pivot: ${pv}`,`Part: [${list(order.slice(lo,hi+1))}]`,3);
  while(i<=gt){
    const v=A[order[i]];comps++;
    view('COMPARE',`Where does ${v} go?`,`Smaller than, equal to, or bigger than ${pv}?`,4);
    if(v<pv){swap(lt,i);lt++;i++;view('SMALLER',`${v} < ${pv}: move it to the left`,'It joins the smaller group.',5)}
    else if(v>pv){swap(i,gt);gt--;view('BIGGER',`${v} > ${pv}: move it to the right`,'It joins the bigger group.',6)}
    else{i++;view('PIVOT',`${v} = ${pv}: keep it in the middle`,'Equal values are grouped together.',7)}
  }
  for(let k=lt;k<=gt;k++)done.add(order[k]);
  add('PLACED',gt>lt?`All values equal to ${pv} are in their final places`:`${pv} is in its final place`,'Only the smaller and bigger parts still need sorting.',8);
  opt(lo,lt-1,depth-1);opt(gt+1,hi,depth-1);
}
add('START',`Sort ${n} numbers from small to big`,O?'Idea: random pivot, three groups, and a safety limit.':M?'Idea: split into halves, then merge them in order.':'Idea: pick a pivot, then put smaller numbers left and bigger numbers right.',0);
if(O)opt(0,n-1,2*n.toString(2).length);else if(M)merge(0,n-1);else quick(0,n-1);
order.forEach(i=>done.add(i));
add('SORTED',`Sorted! ${comps} comparisons`,list(order),0);
const $=id=>document.getElementById(id),stage=$('stage'),mx=Math.max(...A.map(Math.abs),1);
const el=(c,html='')=>{const d=document.createElement('div');d.className=c;d.innerHTML=html;stage.appendChild(d);return d};
$('code').innerHTML=CODE.map(l=>`<div>${l}</div>`).join('');
const keys=O?{check:'Checking',small:'< pivot',pivot:'= pivot',big:'> pivot',now:'Not checked',done:'Final place'}:M?{small:'Left half',big:'Right half',check:'Comparing',now:'Merged',done:'Sorted'}:{pivot:'Pivot',check:'Checking',small:'≤ pivot',big:'> pivot',now:'Not checked',done:'Final place'};
$('key').innerHTML=Object.entries(keys).map(([k,v])=>`<span><i style="background:${C[k]}"></i>${v}</span>`).join('');
if(M){el('row','INPUT').style.top='6px';el('row','RESULT').style.top='196px'}
const bars=A.map(v=>el('bar',v)),tags=A.map(()=>el('tag')),line=el('line');let brs=[],at=0,timer=null;
function draw(){
  const s=steps[at],W=Math.min(72,(stage.clientWidth-20)/n),x0=(stage.clientWidth-W*n)/2;
  const base=M?[178,352]:[310],H=M?105:220,h=v=>30+H*Math.abs(v)/mx;
  A.forEach((v,i)=>{const b=bars[i],top=base[s.row[i]]-h(v),c=s.cls[i];
    Object.assign(b.style,{left:x0+s.slot[i]*W+3+'px',width:W-6+'px',height:h(v)+'px',top:top+'px',background:C[c],
      boxShadow:c==='check'||c==='pivot'?`0 0 0 4px ${C[c]}55`:'none',color:c==='wait'?'#475569':'#fff',fontSize:Math.min(17,W/2.4)+'px'});
    Object.assign(tags[i].style,{left:x0+s.slot[i]*W+'px',width:W+'px',top:base[s.row[i]]+5+'px',color:C[c]});tags[i].textContent=s.tags[i]||''});
  brs.forEach(b=>b.remove());
  brs=s.br.map(([a,b,text,col])=>{const d=el('br',text);Object.assign(d.style,{left:x0+a*W+3+'px',width:(b-a+1)*W-6+'px',top:M?'8px':'342px',borderColor:col,color:col});return d});
  line.style.display=s.pv===undefined?'none':'block';
  if(s.pv!==undefined){line.style.top=base[0]-h(A[s.pv])+'px';line.innerHTML=`<span style="position:absolute;right:0;bottom:1px">pivot = ${A[s.pv]}</span>`}
  $('t').textContent=s.t;$('d').textContent=s.d;$('badge').textContent=s.phase;
  $('badge').style.background=$('msg').style.borderColor=PH[s.phase];
  [...$('code').children].forEach((c,i)=>c.className=i===s.line?'on':'');
  $('seek').value=at;$('count').textContent=`Step ${at+1} of ${steps.length} · Comparisons: ${s.comps} · ${M?'Writes':'Swaps'}: ${s.moves}`;}
function go(i){at=Math.max(0,Math.min(steps.length-1,i));draw()}
function stop(){clearTimeout(timer);timer=null;$('play').textContent='▶ Play'}
function tick(){go(at+1);if(at===steps.length-1)return stop();timer=setTimeout(tick,[2800,2000,1300,800,400][$('speed').value-1])}
$('play').onclick=()=>{if(timer)return stop();if(at===steps.length-1)go(0);$('play').textContent='❚❚ Pause';timer=setTimeout(tick,300)};
$('next').onclick=()=>{stop();go(at+1)};$('back').onclick=()=>{stop();go(at-1)};$('reset').onclick=()=>{stop();go(0)};
$('skip').onclick=()=>{stop();let i=at+1;while(i<steps.length-1&&!['PLACED','MERGED'].includes(steps[i].phase))i++;go(i)};
$('seek').max=steps.length-1;$('seek').oninput=e=>{stop();go(+e.target.value)};
$('full').onclick=()=>document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen();
document.onkeydown=e=>{const k={ArrowRight:'next',PageDown:'next',ArrowLeft:'back',PageUp:'back',' ':'play'}[e.key];if(!k)return;e.preventDefault();
  if($('intro').style.display==='none')$(k).onclick();else if(k!=='back')$('go').onclick()};
window.onresize=draw;draw();
</script></body></html>
"""

def _show(doc, height):
    frame = f'<iframe srcdoc="{html.escape(doc)}" width="100%" height="{height}" style="border:0" allowfullscreen></iframe>'
    display({"text/html": frame}, raw=True)

def _chart_page(title, xs, series, ylabel, bars):
    args = ",".join(json.dumps(v) for v in (xs, series, ylabel, bars))
    _show(f"""<!DOCTYPE html><meta charset="utf-8"><style>
body{{margin:0;padding:12px;font-family:system-ui,Arial,sans-serif;background:#f4f6fb;color:#1e293b;text-align:center}}
.card{{background:#fff;border-radius:14px;box-shadow:0 2px 10px #0f172a14;padding:12px}}h3{{margin:0 0 8px}}
button{{border:0;border-radius:9px;padding:7px 14px;font-weight:700;background:#e2e8f0;cursor:pointer;margin-top:8px}}
{CHART_CSS}</style><div class="card"><h3>{html.escape(title)}</h3><div id="g"></div><button onclick="show()">↺ Replay</button></div>
<script>{CHART_JS}
const show=()=>chart(document.getElementById('g'),{args});
// start the animation when the chart scrolls into view
new IntersectionObserver((e,o)=>{{if(e[0].isIntersecting){{show();o.disconnect()}}}}).observe(document.body);
</script>""", 470)

def line_chart(title, sizes, results, ylabel="Time (ms)"):
    """results is {name: [one value for each size]}"""
    colors = ["#e11d48", "#0d9488", "#4f46e5", "#d97706"]
    series = [{"name": n, "color": colors[i % 4], "y": y} for i, (n, y) in enumerate(results.items())]
    _chart_page(title, list(sizes), series, ylabel, False)

def bar_chart(title, values, ylabel="KB"):
    """values is {name: number}"""
    series = [{"y": list(values.values()), "colors": ["#e11d48", "#0d9488", "#4f46e5"]}]
    _chart_page(title, list(values), series, ylabel, True)

def _animate(numbers, algo, title):
    doc = (PAGE.replace("__DATA__", json.dumps(list(numbers)))
               .replace("__CSS__", CHART_CSS).replace("__CHART__", CHART_JS)
               .replace("__ALGO__", algo).replace("__TITLE__", title))
    _show(doc, 720)

def quicksort_animation(numbers):
    _animate(numbers, "quick", "Quick Sort")

def optimised_quicksort_animation(numbers):
    _animate(numbers, "opt", "Optimised Quick Sort")

def mergesort_animation(numbers):
    _animate(numbers, "merge", "Merge Sort")