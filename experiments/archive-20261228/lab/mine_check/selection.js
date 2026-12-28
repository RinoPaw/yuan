'use strict';
const MineEngine=(()=>{
const {tanh,sqrt,max,min}=Math;
const names=['偏置','光泽 x','纹理 z','光泽 × 纹理','光泽曲线','纹理曲线','光泽平方','纹理平方','乘积曲线','光泽曲线 × 纹理','光泽 × 纹理曲线'];
const expl=['1','x','z','x × z','tanh(3x)','tanh(3z)','x²','z²','tanh(3xz)','tanh(3x) × z','x × tanh(3z)'];
const deps=[[],[],[],[1,2],[1],[2],[1,1],[2,2],[3],[4,2],[1,5]];
const clamp=(x,low=0,high=1)=>min(high,max(low,x));
function fields(x,z){
 const a=tanh(3*x),b=tanh(3*z);
 return [1,x,z,x*z,a,b,x*x,z*z,tanh(3*x*z),a*z,x*b]
}
function value(m,f){let y=0;for(let i=0;i<m.g.length;i++)y+=m.w[i]*f[m.g[i]];return y}
function fit(g,s){
 const n=g.length,M=g.map((j,i)=>[...g.map((k,l)=>s.reduce((v,r)=>v+r.f[j]*r.f[k],i==l?.04:0)),s.reduce((v,r)=>v+r.f[j]*r.y,0)]);
 for(let j=0;j<n;j++){
  let pivot=j;
  for(let i=j+1;i<n;i++)if(Math.abs(M[i][j])>Math.abs(M[pivot][j]))pivot=i;
  if(pivot!=j)[M[j],M[pivot]]=[M[pivot],M[j]];
  for(let i=j+1;i<n;i++){const a=M[i][j]/M[j][j];for(let k=j;k<=n;k++)M[i][k]-=a*M[j][k]}
 }
 const w=Array(n);
 for(let j=n-1;j>=0;j--){let b=M[j][n];for(let k=j+1;k<n;k++)b-=M[j][k]*w[k];w[j]=b/M[j][j]}
 return {g,w}
}
class Yuan{
 constructor(o){this.o=o;this.m={g:[0,1,2],w:[0,0,0]};this.bank=[];this.serial=0;this.old=[];this.samples=[];this.prev=null}
 observe(row,y,t){
  const f=fields(row.x,row.z);this.samples.push({f,y});
  if(this.samples.length<12)return null;
  const m=this.m,g=m.g,c=[];
  const add=(op,b,id=null,slot=null)=>{
   const loss=this.samples.reduce((v,r)=>v+(value(b,r.f)-r.y)**2,0)/12;
   c.push({op,b,id,slot,loss,cost:loss+.006*(b.g.length-3)})
  };
  add('keep',m);
  if(this.old.length){
   add('refit',fit(g,this.old));
   const mandatory=g.flatMap(k=>deps[k]);
   for(let k=3;k<11;k++){
    if(!g.includes(k)&&g.length<6&&deps[k].every(d=>g.includes(d)))add('grow',fit([...g,k].sort((a,b)=>a-b),this.old),k);
    else if(this.o.prune&&g.includes(k)&&!mandatory.includes(k))add('prune',fit(g.filter(i=>i!=k),this.old),k)
   }
  }
  for(const b of this.bank)add('recall',b.m,null,b.slot);
  let best=c.reduce((a,b)=>a.cost<=b.cost?a:b);
  if(best.cost+.002>=c[0].cost)best=c[0];
  let saved=null;
  if(this.o.memory&&c[0].loss<.045&&c.every(r=>r.op!='recall'||r.loss>1.25*c[0].loss+.002)){
    saved=++this.serial;this.bank=[...this.bank,{slot:saved,m,t}].slice(-4)
  }
  this.old=this.old.concat(this.samples).slice(-36);this.samples=[];
  this.m=best.op=='recall'?best.b:fit(best.b.g,this.old);
  const e={t,before:m,after:this.m,op:best.op,id:best.id,slot:best.slot,saved,loss:c[0].loss,alt:best.loss,candidates:c};
  if(['grow','prune','recall'].includes(e.op))this.prev=e;
  return e
 }
}
function mlp(p,x,z){
 const h=(p.length-1)/4;let a=p[h*4],b=[];
 for(let i=0;i<h;i++){let r=tanh(p[i]*x+p[i+h]*z+p[i+2*h]);a+=p[3*h+i]*r;b.push(r)}
 return {a,b}
}
class Neural{
 constructor(o,p){this.mode=o.mode;this.p=p.slice();this.h=o.width;this.m=p.map(()=>0);this.v=p.map(()=>0);this.age=0;this.buf=[];this.last=0}
 observe(r,y,t){
  if(this.mode=='frozen')return;
  this.buf.push([r.x,r.z,y]);if(this.buf.length>12)this.buf.shift();
  let batch=this.mode=='batch';
  if(batch&&this.buf.length<12)return;
  const h=this.h,p=this.p,lr=batch?.03:.05;
  for(let step=0;step<(batch?96:4);step++){
   const grad=p.map(()=>0);
   for(let [x,z,b] of this.buf){
    const pred=mlp(p,x,z),err=(pred.a-b)/this.buf.length;
    for(let i=0;i<h;i++){
     const u=pred.b[i],v=err*p[3*h+i]*(1-u**2);
     grad[i]+=v*x;grad[i+h]+=v*z;grad[i+h*2]+=v;grad[i+h*3]+=err*u
    }
    grad[4*h]+=err
   }
   this.age++;
   const a=1-.9**this.age,b=1-.999**this.age;
   for(let i=0;i<p.length;i++){
    let m=this.m[i]=.9*this.m[i]+.1*grad[i],v=this.v[i]=.999*this.v[i]+.001*grad[i]**2;
    p[i]-=lr*(m/a)/(sqrt(v/b)+1e-8)
   }
  }
  this.last=t;if(batch)this.buf=[]
 }
}
const ends=[120,240,300,360,420,480];
let revisitAfter=240;
const region=t=>ends.findIndex(l=>t<=l);
function unpack(str){const buf=Uint8Array.from(atob(str),c=>c.charCodeAt(0));return new Float64Array(buf.buffer)}
function newMap(seed){
 let v=seed>>>0;
 const r=()=>{v=(v+0x6d2b79f5)>>>0;let t=Math.imul(v^v>>>15,1|v);t^=t+Math.imul(t^t>>>7,61|t);return ((t^t>>>14)>>>0)/4294967296};
 let a=[];
 for(let h=0;h<480;h++){
  for(let j=0;j<8;j++)a.push(2*r()-1);
  for(let j=0;j<4;j++)a.push(.2+1.2*r());
  for(let j=0;j<4;j++)a.push(.035*sqrt(-2*Math.log(1-r()))*Math.cos(2*Math.PI*r()));
  a.push(r(),r(),r(),Math.floor(4*r()))
 }
 return a
}
function encounter(data,t){
 const start=(t-1)*20,d=data.slice(start,start+20);
 const sites=[0,1,2,3].map(j=>({x:d[2*j],z:d[2*j+1],dist:d[8+j],seal:j>1}));
 return {t,sites,free:d[18]<.22?d[19]:-1,dice:[d[16],d[17]],noise:d.slice(12,16)}
}
function getValue(pred,row){
 return (row.seal?.81:1)*(5+4*clamp(pred,-1,1)+(row.seal?3:0))-row.dist-(row.seal?.65:0)
}
function result(e,j){
 const {x,z,dist,seal}=e.sites[j],ok=!seal||(e.dice[0]<.9&&e.dice[1]<.9);
 const y=clamp((region(e.t)%2?.80*tanh(3*x):x*z)+e.noise[j],-1,1);
 return {j,y:ok?y:null,ok,net:(ok?5+4*y+(seal?3:0):0)-dist-(seal?.65:0)}
}
class Crew{
 constructor(brain){this.b=brain;this.k=[0,0];this.n=[0,0];this.total=this.back=this.count=this.fail=0;this.last=null;this.err=[]}
 plan(e){
  const open=this.k.every((a,i)=>this.n[i]>=2&&a/this.n[i]>=.75);
  const pred=e.sites.map(r=>this.b.m instanceof Array?mlp(this.b.p,r.x,r.z).a:value(this.b.m,fields(r.x,r.z)));
  const score=e.sites.map((r,i)=>getValue(pred[i],r));
  let j=e.free;
  if(j<0){j=0;for(let i=1;i<(open?4:2);i++)if(score[i]>score[j])j=i}
  return {pred,score,j,open,random:e.free>=0}
 }
 commit(e,plan){
  const j=plan.j,r=result(e,j);
  if(j>1)for(let i=0;i<2;i++){this.n[i]++;if(e.dice[i]<.90)this.k[i]++;else break}
  this.total+=r.net;if(e.t>revisitAfter)this.back+=r.net;
  let ev=null;
  if(r.ok){
   this.count++;this.err.push((plan.pred[j]-r.y)**2);if(this.err.length>12)this.err.shift();
   ev=this.b.observe(e.sites[j],r.y,e.t)
  }else this.fail++;
  this.last={...r,t:e.t,guess:plan.pred[j],random:plan.random};return ev
 }
 snap(){return {total:this.total,back:this.back,count:this.count,fail:this.fail,last:this.last,mse:this.err.length?this.err.reduce((a,b)=>a+b,0)/this.err.length:null}}
}
class Run{
 constructor(o,survey){
  this.o=o;this.t=0;const id=o.map;
  this.data=id<8?unpack(survey.maps[id]):newMap(id);
  this.y=new Crew(new Yuan(o));this.n=new Crew(new Neural(o,survey.weights[o.width][id%8]));
  this.history=[];this.events=[];this.record(null)
 }
 record(event){
  const e=this.t==480?null:encounter(this.data,this.t+1),{n,y}=this;
  const next=e?{sites:e.sites,t:e.t,nn:n.plan(e),yy:y.plan(e)}:null;
  this.history.push({t:this.t,next,event,prev:y.b.prev,yy:{...y.snap(),m:y.b.m,bank:y.b.bank,batch:y.b.samples.length},nn:{...n.snap(),p:n.b.p.slice(),lastUp:n.b.last}})
 }
 step(){
  if(this.t>=480)return;
  const n=this.history[this.t].next,e=encounter(this.data,++this.t);
  const ev=this.y.commit(e,n.yy);this.n.commit(e,n.nn);
  if(ev)this.events.push(ev);this.record(ev)
 }
 at(t){t=clamp(Math.round(t),0,480);while(this.t<t)this.step();return this.history[t]}
 change(t){let n=t;while(n<480){const r=this.at(++n);if(r.prev?.t===n)return n}return 480}
 mine(t,j){return result(encounter(this.data,t),j)}
}
return {Run,names,expl,deps,mlp,clamp,ends,region,fields,value,getValue,setRevisitAfter:v=>revisitAfter=v,getRevisitAfter:()=>revisitAfter}
})();
if(typeof module!=='undefined')module.exports=MineEngine;
const {Run,names,expl,deps,mlp,clamp,ends,region,fields,value,setRevisitAfter,getRevisitAfter}=MineEngine;
const icons={
eye:'M2 12Q12 -4 22 12Q12 28 2 12Z M15 12a3 3 0 1 1-6 0a3 3 0 1 1 6 0',
pick:'m3 21 12-12m-2-3 5 5M5 5q11-5 15 12L5 5Z',
chart:'M4 20V10h4v10h-4Zm6 0V4h4v16h-4Zm6 0V7h4v13h-4Z',book:'M12 6Q6 3 2 5V19Q7 17 12 20Q17 17 22 19V5Q17 3 12 6V20',
tune:'M3 6h4m4 0h10M3 12h11m4 0h3M3 18h5m4 0h9M7 4h4v4H7ZM14 10h4v4h-4ZM8 16h4v4H8Z',
expand:'M4 9V4h5M15 4h5v5M20 15v5h-5M9 20H4v-5',reset:'M4 11A8 8 0 1 1 5 17M4 5v6h6',map:'m3 6 6-3 6 3 6-3v15l-6 3-6-3-6 3Zm6-3v15m6-12v15',
play:'M6 4v16l14-8Z',pause:'M7 5h3v14H7Zm7 0h3v14h-3Z',
step:'M4 5v14l11-7ZM19 5v14',skip:'M2 5v14l9-7ZM12 5v14l9-7Z',
prev:'M20 5v14l-11-7ZM5 5v14',wave:'M2 12h5l3-9 4 18 3-9h5',list:'M3 6h1m4 0h13M3 12h1m4 0h13M3 18h1m4 0h13',x:'M5 5 19 19M5 19 19 5',
yy:'M12 21V11M12 14Q12 3 3 5Q3 14 12 14ZM12 11Q12 1 21 3Q21 12 12 11Z',
nn:'M6 8 10 5m4 0 4 3M6 16l4 3m4 0 4-3M5 10v4M19 10v4M6 10l12 4M6 14l12-4M5 6a2 2 0 1 0 .01 4A2 2 0 0 0 5 6M19 6a2 2 0 1 0 .01 4A2 2 0 0 0 19 6M5 14a2 2 0 1 0 .01 4A2 2 0 0 0 5 14M19 14a2 2 0 1 0 .01 4A2 2 0 0 0 19 14M12 2a2 2 0 1 0 .01 4A2 2 0 0 0 12 2M12 18a2 2 0 1 0 .01 4A2 2 0 0 0 12 18',
gem:'M2 9 7 3h10l5 6-10 12ZM2 9h20M7 3l5 18 5-18',down:'m6 9 6 6 6-6',right:'m9 6 6 6-6 6',back:'M19 12H5m6-6-6 6 6 6',
sound:'M4 9v6h4l5 4V5L8 9H4Zm12-1q4 4 0 8m2-11q6 7 0 14',mute:'M4 9v6h4l5 4V5L8 9H4Zm12 0 5 6m0-6-5 6',
};
const ic=k=>`<svg aria-hidden="true" class="ic" viewBox="0 0 24 24"><path d="${icons[k]}" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" fill="${['play','pause','step','skip','prev'].includes(k)?'currentColor':'none'}"/></svg>`;
document.querySelectorAll('[data-ic]').forEach(n=>n.insertAdjacentHTML('afterbegin',ic(n.dataset.ic)));
const cls={yy:'#62e7b6',nn:'#8dbbff',gold:'#ffd17c',grow:'#65eaba',prune:'#ff8b88',recall:'#c5a4ff',keep:'#b2c1d5',refit:'#91bdff'};
const shade=['#65ddfe','#c3a5ff','#ffc16f','#6ae9b1'];
const ops={keep:'保留',refit:'重拟合',recall:'召回',grow:'增点',prune:'剪枝'};
const labels=['甲矿初探','乙矿初探','重返甲矿','重返乙矿','再访甲矿','再访乙矿'];
const modes={batch:'分批微调',frozen:'冻结权重',now:'逐次微调'};
const scenarios={
 monsoon:{name:'季风轮回',parts:[96,96,...Array(12).fill(24)],revisitAfter:192},
 classic:{name:'原始轮换',parts:[120,120,60,60,60,60],revisitAfter:240}
};
function phaseLabel(i){
 if(settings.scenario==='classic')return labels[i];
 if(i===0)return '甲矿学习';if(i===1)return '乙矿学习';
 return `季风 ${Math.floor((i-2)/2)+1} · ${i%2?'乙矿':'甲矿'}`;
}
const f=(v,n=2)=>v==null?'—':v.toFixed(n);
const sign=(v,n=2)=>v==null?'—':(v>0?'+':'')+f(v,n).replace('-','−');
const letter=j=>'ABCD'[j];
const optName=n=>n<8?`矿图 ${String(n+1).padStart(2,'0')}`:`新图 ${n}`;
const accNum=n=>n<8?83261001+n:`自定义 ${n}`;
const descriptor=e=>e.op=='recall'?`召回记忆 ${e.slot}`:e.op=='grow'?`接入${names[e.id]}`:e.op=='prune'?`剪去${names[e.id]}`:e.op=='refit'?'重新拟合':'保留结构';
const explainEvent=e=>`第 ${e.t} 次 · ${descriptor(e)}　${e.before.g.length} → ${e.after.g.length} 项`;
function graph(key,s,hidden=false,big=false){
 const N=key=='nn',d=s[key],c=cls[key],choice=s.next?.[key]?.j,r=s.next?.sites[choice],show=r&&!hidden;
 let links='',nodes='',foot='';
 const text=(x,y,content,fill='#bfcee0',size=13,w=500,attr='')=>`<text x="${x}" y="${y}" dy=".35em" text-anchor="middle" font-size="${size}" fill="${fill}" font-weight="${w}" ${attr}>${content}</text>`;
 const line=(a,b,v,bright,cx=null)=>{
   const col=cx||(v<-.00001?'#ed967e':c),alpha=bright?.98:.28+.60*clamp(Math.abs(v)*1.5);
   links+=`<path d="M${a} L${b}" stroke="${col}" stroke-opacity="${alpha}" stroke-width="${(N?1:1.5)+clamp(Math.abs(v))*1.7}" fill="none" ${Math.abs(v)<.00001?'stroke-dasharray="5 4"':''}/>`;
 };
 const circle=(a,label,c,r=17,bubble=null)=>{
   const [x,y]=a;
   let flash=bubble?`<circle class="pulse" cx="${x}" cy="${y}" r="${r+5}" fill="none" stroke="${bubble}" stroke-width="2"/>`:'';
   nodes+=`${flash}<circle cx="${x}" cy="${y}" r="${r+5}" fill="${c}" opacity=".08"/><circle cx="${x}" cy="${y}" r="${r}" fill="#0f1a29" stroke="${c}" stroke-width="1.6"/>${text(x,y,label,c,label.length>3?11:14,650)}`;
 };
 const input=(pt,i)=>{
   circle(pt,i==0?'1':i==1?'x':'z','#c3d3e6',14);
   nodes+=text(pt[0],pt[1]+27,i==0?'偏置':i==1?'光泽':'纹理','#adbfd5',13)
 };
 let out=[231,115];
 const inpts=N?[[28,63],[28,166]]:[[28,34],[28,107],[28,181]];
 const pred=show?s.next[key].pred[choice]:null;
 if(N){
  let h=(d.p.length-1)/4,vals=show?mlp(d.p,r.x,r.z).b:[];
  const pts=Array.from({length:h},(_,i)=>[129,115+(i-(h-1)/2)*(h===7?30:65)]);
  pts.forEach((pt,i)=>{
   line(inpts[0],pt,d.p[i]);line(inpts[1],pt,d.p[h+i]);line(pt,out,d.p[3*h+i]);
   const a=vals[i],col=a<0?'#ffab94':c;
   nodes+=`<circle cx="129" cy="${pt[1]}" r="10" stroke-width="1.5" fill="#13243a" stroke="${c}"/><circle cx="129" cy="${pt[1]}" r="${a==null?3:2+Math.abs(a)*6}" fill="${col}"/>`
