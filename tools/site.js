/* Shared widget library. Everything a widget needs hangs off DS; see AUTHORING.md. */
const DS=(()=>{
const C={ink:'#1b1b2b',blue:'#2a3c78',red:'#ab4733',green:'#1a6247',amber:'#b9791a',gold:'#e2b55a',purple:'#75518f',muted:'#6b675f',line:'#ded6c6',paper:'#f6f2e9',card:'#fffdf8'};
const $=id=>document.getElementById(id);
/* deterministic random numbers (mulberry32 + Box-Muller) */
function rng(seed){let a=seed>>>0,spare=null;const u=()=>{a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
 const n=(m=0,s=1)=>{if(spare!==null){const v=spare;spare=null;return m+s*v}const r=Math.sqrt(-2*Math.log(1-u())),t=2*Math.PI*u();spare=r*Math.sin(t);return m+s*r*Math.cos(t)};
 const int=(lo,hi)=>lo+Math.floor(u()*(hi-lo+1));const shuffle=x=>{x=x.slice();for(let i=x.length-1;i>0;i--){const j=int(0,i);[x[i],x[j]]=[x[j],x[i]]}return x};
 return Object.assign(()=>u(),{u,n,int,shuffle,pick:x=>x[int(0,x.length-1)],exp:(rate=1)=>-Math.log(1-u())/rate,normals:k=>Array.from({length:k},()=>n())})}
const sum=x=>x.reduce((a,b)=>a+b,0),mean=x=>sum(x)/x.length,sd=x=>{const m=mean(x);return Math.sqrt(sum(x.map(v=>(v-m)**2))/(x.length-1))};
const quantile=(x,q)=>{x=x.slice().sort((a,b)=>a-b);const h=(x.length-1)*q,i=Math.floor(h);return x[i]+(h-i)*((x[i+1]??x[i])-x[i])};
const fmt=(v,d=2)=>Number.isFinite(v)?v.toLocaleString('en-US',{maximumFractionDigits:d,minimumFractionDigits:0}):'n/a';
const range=(a,b,n)=>Array.from({length:n},(_,i)=>a+(b-a)*i/(n-1));
const NS='http://www.w3.org/2000/svg';
function el(parent,tag,attrs={},text){const e=document.createElementNS(NS,tag);for(const k in attrs)e.setAttribute(k,attrs[k]);if(text!=null)e.textContent=text;if(parent)parent.appendChild(e);return e}
function svg(target,w=640,h=300,label=''){const t=typeof target==='string'?$(target):target;t.innerHTML='';const s=el(null,'svg',{viewBox:`0 0 ${w} ${h}`,role:'img','aria-label':label});t.appendChild(s);return s}
function ticks(a,b,n=5){const s=(b-a)/n,p=10**Math.floor(Math.log10(s)),m=[1,2,2.5,5,10].find(k=>k*p>=s*.999)*p,r=[];for(let v=Math.ceil(a/m-1e-9)*m;v<=b+m*1e-6;v+=m)r.push(+v.toPrecision(12));return r}
/* plot(target,{x:[a,b],y:[a,b],xlabel,ylabel,label,w,h,xlog,ylog,xticks,yticks,xfmt,yfmt}) */
function plot(target,o){const w=o.w||640,h=o.h||300,L=o.left||58,R=16,TP=o.top||16,B=o.xlabel?46:28,s=svg(target,w,h,o.label||o.ylabel||'chart');
 const mk=(d,log,a,b)=>{const f=log?Math.log10:v=>v,[p,q]=d.map(f);return v=>a+(f(v)-p)/(q-p)*(b-a)};const X=mk(o.x,o.xlog,L,w-R),Y=mk(o.y,o.ylog,h-B,TP);
 const pw=(a,b)=>{const r=[];for(let e=Math.ceil(Math.log10(a)-1e-9);e<=Math.log10(b)+1e-9;e++)r.push(10**e);return r};
 const g=el(s,'g');(o.yticks||(o.ylog?pw(...o.y):ticks(...o.y,4))).forEach(v=>{el(g,'line',{x1:L,x2:w-R,y1:Y(v),y2:Y(v),stroke:C.line});el(g,'text',{x:L-8,y:Y(v)+4,'text-anchor':'end','font-size':12,fill:C.muted},o.yfmt?o.yfmt(v):fmt(v,4))});
 (o.xticks||(o.xlog?pw(...o.x):ticks(...o.x,6))).forEach(v=>el(g,'text',{x:X(v),y:h-B+18,'text-anchor':'middle','font-size':12,fill:C.muted},o.xfmt?o.xfmt(v):fmt(v,4)));
 el(g,'line',{x1:L,x2:w-R,y1:h-B,y2:h-B,stroke:C.muted});if(o.xlabel)el(g,'text',{x:(L+w-R)/2,y:h-6,'text-anchor':'middle','font-size':13,fill:C.ink},o.xlabel);if(o.ylabel)el(g,'text',{x:14,y:(TP+h-B)/2,'text-anchor':'middle','font-size':13,fill:C.ink,transform:`rotate(-90 14 ${(TP+h-B)/2})`},o.ylabel);
 const layer=el(s,'g'),path=p=>p.map((q,i)=>(i?'L':'M')+X(q[0]).toFixed(1)+' '+Y(q[1]).toFixed(1)).join('');
 return{svg:s,layer,X,Y,w,h,L,B,clear(){layer.innerHTML=''},
  line:(p,a={})=>p.length?el(layer,'path',{d:path(p),fill:'none',stroke:a.color||C.blue,'stroke-width':a.width||2.2,'stroke-dasharray':a.dash||'none','stroke-linejoin':'round',opacity:a.opacity??1}):null,
  area:(p,a={})=>el(layer,'path',{d:path(p)+`L${X(p.at(-1)[0])} ${Y(a.base??o.y[0])}L${X(p[0][0])} ${Y(a.base??o.y[0])}Z`,fill:a.color||C.blue,opacity:a.opacity??.2}),
  dots:(p,a={})=>p.map(q=>el(layer,'circle',{cx:X(q[0]),cy:Y(q[1]),r:a.r||4,fill:a.color||C.blue,opacity:a.opacity??.8,stroke:a.stroke||'none'})),
  bar:(x0,x1,y,a={})=>el(layer,'rect',{x:Math.min(X(x0),X(x1))+.5,y:Math.min(Y(y),Y(a.base??o.y[0])),width:Math.max(0,Math.abs(X(x1)-X(x0))-1),height:Math.abs(Y(y)-Y(a.base??o.y[0])),fill:a.color||C.blue,opacity:a.opacity??.85}),
  vline:(x,a={})=>{el(layer,'line',{x1:X(x),x2:X(x),y1:TP,y2:h-B,stroke:a.color||C.red,'stroke-width':a.width||2,'stroke-dasharray':a.dash||'none'});if(a.text)el(layer,'text',{x:X(x)+(a.anchor==='end'?-6:6),y:a.ty||TP+12,'text-anchor':a.anchor||'start','font-size':12.5,'font-weight':600,fill:a.color||C.red},a.text)},
  hline:(y,a={})=>{el(layer,'line',{x1:L,x2:w-R,y1:Y(y),y2:Y(y),stroke:a.color||C.red,'stroke-width':a.width||2,'stroke-dasharray':a.dash||'none'});if(a.text)el(layer,'text',{x:w-R-4,y:Y(y)-6,'text-anchor':'end','font-size':12.5,'font-weight':600,fill:a.color||C.red},a.text)},
  text:(x,y,t,a={})=>el(layer,'text',{x:X(x)+(a.dx||0),y:Y(y)+(a.dy||0),'text-anchor':a.anchor||'start','font-size':a.size||12.5,'font-weight':a.weight||600,fill:a.color||C.ink},t)}}
function hist(x,a,b,k){const c=Array(k).fill(0);x.forEach(v=>{const i=Math.floor((v-a)/(b-a)*k);if(i>=0&&i<k)c[i]++;else if(v===b)c[k-1]++});return c.map((n,i)=>({x0:a+(b-a)*i/k,x1:a+(b-a)*(i+1)/k,n}))}
/* stepper(rootId,{frames,draw(frame,i),delay,labels}): builds Play / Back / Next / Reset and a status line (frame.say, HTML) */
function stepper(root,o){const r=typeof root==='string'?$(root):root,c=document.createElement('div');c.className='controls';c.innerHTML='<button type="button" class="btn main">Play</button><button type="button" class="btn">Back</button><button type="button" class="btn">Next</button><button type="button" class="btn">Reset</button><span class="mono" style="font:600 .82rem var(--mono);color:var(--muted)"></span>';const st=document.createElement('div');st.className='status';st.setAttribute('aria-live','polite');r.append(c,st);
 const[p,b,n,z]=c.querySelectorAll('button'),k=c.querySelector('span');let i=0,t=null,F=o.frames;const show=()=>{o.draw(F[i],i);st.innerHTML=F[i].say||'';k.textContent=`${i+1} / ${F.length}`;b.disabled=i===0;n.disabled=i===F.length-1};const stop=()=>{clearInterval(t);t=null;p.textContent='Play'};
 p.onclick=()=>{if(t)return stop();if(i===F.length-1)i=-1;p.textContent='Pause';const go=()=>{if(i>=F.length-1)return stop();i++;show();if(i===F.length-1)stop()};t=setInterval(go,o.delay||1500);go()};
 n.onclick=()=>{stop();if(i<F.length-1){i++;show()}};b.onclick=()=>{stop();if(i>0){i--;show()}};z.onclick=()=>{stop();i=0;show()};show();return{set(f){stop();F=f;i=0;show()},go(j){stop();i=j;show()}}}
/* slider(container,{label,min,max,step,value,fmt,on(v)}) returns the input */
function slider(parent,o){const p=typeof parent==='string'?$(parent):parent,l=document.createElement('label');l.className='slider';l.innerHTML='<span></span><input type="range"><output></output>';l.firstChild.textContent=o.label;const i=l.children[1],u=l.children[2];Object.assign(i,{min:o.min,max:o.max,step:o.step||1,value:o.value});const f=o.fmt||(v=>fmt(v,3));const go=()=>{u.textContent=f(+i.value);o.on&&o.on(+i.value)};i.oninput=go;u.textContent=f(o.value);p.appendChild(l);return i}
function button(parent,text,fn,main){const b=document.createElement('button');b.type='button';b.className='btn'+(main?' main':'');b.textContent=text;b.onclick=()=>fn(b);(typeof parent==='string'?$(parent):parent).appendChild(b);return b}
function table(target,cols,rows,cls){(typeof target==='string'?$(target):target).innerHTML='<table class="mini"><thead><tr>'+cols.map(c=>`<th>${c}</th>`).join('')+'</tr></thead><tbody>'+rows.map((r,i)=>`<tr class="${cls?cls(r,i)||'':''}">`+r.map(v=>`<td>${v??'<i>NULL</i>'}</td>`).join('')+'</tr>').join('')+'</tbody></table>'}
return{C,$,rng,sum,mean,sd,quantile,fmt,range,el,svg,ticks,plot,hist,stepper,slider,button,table,typeset:e=>window.MathJax?.typesetPromise?.([e])}})();

document.addEventListener('click',async e=>{const t=e.target.closest('button,.menu-panel a');if(!t){if(!e.target.closest('.menu'))document.querySelector('.menu')?.removeAttribute('open');return}
 if(t.matches('.quiz-opt')){const q=t.closest('.quiz-box'),ok=t.dataset.correct==='true',f=q.querySelector('.quiz-feedback');q.querySelectorAll('.quiz-opt').forEach(o=>o.classList.remove('correct','wrong'));t.classList.add(ok?'correct':'wrong');f.className='quiz-feedback '+(ok?'ok':'no');f.innerHTML='<strong>'+(ok?'Correct. ':'Not quite. ')+'</strong>'+t.nextElementSibling.innerHTML;DS.typeset(f)}
 else if(t.matches('.fc-card')){flip(t,t.getAttribute('aria-pressed')!=='true')}
 else if(t.dataset.fc){const g=t.closest('section').querySelector('.fc-grid'),c=[...g.children];if(t.dataset.fc==='shuffle')c.map(x=>[Math.random(),x]).sort((a,b)=>a[0]-b[0]).forEach(x=>g.append(x[1]));c.forEach(x=>flip(x,t.dataset.fc==='all'))}
 else if(t.matches('.ct-btn')){const r=t.closest('.code-tabs'),b=[...r.querySelectorAll('.ct-btn')],i=b.indexOf(t);b.forEach((x,j)=>{x.classList.toggle('active',i===j);x.setAttribute('aria-selected',i===j)});r.querySelectorAll('.ct-panel').forEach((x,j)=>x.classList.toggle('active',i===j))}
 else if(t.matches('.copy')){const x=t.closest('.code').querySelector('pre code').textContent;try{await navigator.clipboard.writeText(x);t.textContent='Copied'}catch{const r=document.createRange();r.selectNodeContents(t.closest('.code').querySelector('pre code'));getSelection().removeAllRanges();getSelection().addRange(r);t.textContent='Press Ctrl+C'}setTimeout(()=>t.textContent='Copy',1800)}});
function flip(c,on){c.setAttribute('aria-pressed',on);c.querySelector('.fc-front').setAttribute('aria-hidden',on);c.querySelector('.fc-back').setAttribute('aria-hidden',!on)}
document.addEventListener('DOMContentLoaded',()=>{const L=[...document.querySelectorAll('.rail a')],S=L.map(a=>document.getElementById(a.hash.slice(1))),bar=document.querySelector('.progress i');const f=()=>{const y=scrollY+innerHeight*.3;let k=0;S.forEach((s,i)=>{if(s.offsetTop<=y)k=i});L.forEach((a,i)=>a.classList.toggle('on',i===k));bar.style.width=100*scrollY/Math.max(1,document.documentElement.scrollHeight-innerHeight)+'%'};addEventListener('scroll',f,{passive:true});f()});
/* Inline formulas wider than their column scroll inside themselves. */
(()=>{const fit=()=>document.querySelectorAll('mjx-container:not([display])').forEach(m=>{m.classList.remove('wide');const p=m.closest('p,li,td,summary,dd,.quiz-fb,div');if(p&&m.getBoundingClientRect().width>p.clientWidth-2&&p.clientWidth)m.classList.add('wide')});
addEventListener('load',()=>window.MathJax?.startup?.promise?.then(()=>{fit();return document.fonts.ready}).then(()=>requestAnimationFrame(fit)));addEventListener('resize',fit);document.addEventListener('click',()=>setTimeout(fit,60))})();
