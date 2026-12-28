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
