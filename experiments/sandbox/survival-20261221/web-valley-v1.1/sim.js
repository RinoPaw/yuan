'use strict';
const TAU=2*Math.PI, {cos,sin,hypot,abs,exp,sqrt,min,max,floor}=Math;
const clamp=(a,b=0,c=1)=>max(b,min(c,a)), gauss=(x,l)=>exp(-((x/l)**2));
const dist=(a,b)=>hypot(a.x-b.x,a.y-b.y), home={x:148,y:14}, cap=12;
function rng(seed){
 let x=seed>>>0;
 return ()=>{x=(x+0x6D2B79F5)>>>0; let t=Math.imul(x^(x>>>15),1|x); t=t+Math.imul(t^(t>>>7),61|t)^t;return ((t^(t>>>14))>>>0)/4294967296};
}
const height=(x,y)=>gauss(x-80,15)*(18-12*gauss(y-72,13));
const river=(i,y)=>(i===0?132:38)+5*sin(y/12);
function weather(x,y,time,storm){
 let n=floor(time),ridge=gauss(x-80,15),h=ridge*(18-12*gauss(y-72,13));
 let temp=14+10*sin(TAU*time/48)-.35*h+2*gauss(x-138,20)*gauss(y-22,18)-2*gauss(x-44,20)*gauss(y-64,18)-(storm&&n>=52&&n<=53?18:0);
 let f=1+.5*ridge-.5*gauss(x-148,22)*gauss(y-14,20), burst=storm&&n===73;
 return {temp,wx:burst?9*f:3*f*cos(TAU*time/12),wy:burst?0:3*f*sin(TAU*time/12)};
}
const dot=(x,y)=>x.reduce((a,b,i)=>a+b*y[i],0);
const rawNames=['体力缺口','取食','熟色','大小','距离','旧记录','庇护'];
const terms=['常量','取食','熟色','大小','距离','旧记录','庇护','缺口 × 取食','熟色 × 大小','缺口 × 庇护'];
const edges=[[],[1],[2],[3],[4],[5],[6],[0,1],[2,3],[0,6]];
const groups=[0,0,0,0,1,1,1,2,2,2], groupNames=['直接','空间','交互'];
function encode(s){return edges.map(e=>e.reduce((t,i)=>t*s[i],1))}
const sig2=1; // observation variance in units of energy squared
function sample(mu,P,z){
  let L=P.map(row=>row.map(()=>0));
  for(let i=0;i<L.length;i++)for(let j=0;j<=i;j++){
   const t=P[i][j]-dot(L[i],L[j]);
   L[i][j]=i===j?sqrt(max(0,t)):t/L[j][j];
  }
  return mu.map((m,i)=>m+dot(L[i],z));
  }
class Mind{
 constructor(seed){
  this.mu=terms.map(()=>0);this.P=terms.map((_,i)=>terms.map((_,j)=>+(i===j)));this.n=0;this.rand=rng(seed);
 }
 score(choices,greedy){
  const z=this.mu.map(()=>greedy?0:sqrt(-2*Math.log(1-this.rand()))*cos(TAU*this.rand()));
  const w=sample(this.mu,this.P,z);
  const rank=choices.map((a,i)=>{
   const v=encode(a.raw);
   return {i,name:a.name,raw:a.raw,v,mean:dot(v,this.mu),score:dot(v,w),tie:this.rand()};
  }).sort((a,b)=>b.score-a.score||b.tie-a.tie);
  return {n:this.n,mu:this.mu.slice(),P:this.P,w,z,rank};
 }
 learn(row,y){
  const v=row.v,p=this.P.map(r=>dot(r,v)),den=sig2+dot(v,p),k=p.map(q=>q/den);
  let err=y-row.mean;
  this.mu=this.mu.map((t,i)=>t+k[i]*err);
  this.P=this.P.map((r,i)=>r.map((u,j)=>u-p[i]*p[j]/den));
  this.n++;
  return {y,err,after:dot(this.mu,v),updated:this.mu.slice(),k};
 }
}
const looks=f=>f.g<20?'花芽':f.g<40?'开花':f.g<100?'青果':f.a>=f.L/2?'软熟':'鲜熟';
const food=f=>f.g>=40&&f.b>0, tone=f=>f.g<40?0:f.g<100?.33:f.a>=f.L/2?.67:1;
const size=f=>f.b<=0?0:f.b<=1/3?1/3:f.b<=2/3?2/3:1;
const fresh=(g=0,b=0,a=0,L=6)=>({g,b,a,L});
const locs=[[116,64,'东坡梨树',[[100,1,1],[70,.5]]],[134,56,'石滩',[[85,.75]]],[80,72,'山口',[[100,1,3,12]]],[44,64,'西坡',[[25],[55,.25]]],[138,22,'河湾',[[60,1/3],[10]]]];
class World{
 constructor(seed=23,storm=false,policy='sample',start=0){
  this.seed=seed;this.storm=storm;this.policy=policy;this.t=0;this.end='';
  this.p={x:116,y:62};this.v={x:0,y:0};this.e=8;
  this.trees=locs.map(([x,y,name,fr])=>({x,y,name,M:18,fr:fr.map(p=>fresh(...p))}));
  this.Q=[2,2];this.S=[6,6];this.ground=[];this.store=[];this.hand=null;
  this.mind=new Mind(seed);this.moves=rng(seed^8756);this.track=[];this.mem=[];
  this.origin={...this.p};this.hist=[];this.events=[];this.count=0;this.active=null;
  // Practice: grow the unattended world before the first observation.
  this.start=start;
  for(let i=0;i<start*600;i++){
   this.age();this.t++;if(this.t%600===0)this.season()
  }
  this.recon();this.decide();
 }
 get day(){return this.t/600}
 get inside(){return dist(this.p,home)<=4}
 get wind(){const v=weather(this.p.x,this.p.y,this.day,this.storm);if(this.inside)v.wx=v.wy=0;return v}
 note(s){this.events.unshift({t:this.t,s});this.events.length=min(12,this.events.length)}
 release(tree,i){const f=tree.fr[i];tree.fr[i]={...fresh(0,0,0,f.L),skip:true}}
 fall(tree,i,w){
  const f=tree.fr[i];if(f.g===100&&w>=12*(1-.5*f.a/f.L)){
   this.ground.push({x:tree.x,y:tree.y,f});this.release(tree,i)
  }
 }
 season(){
  let d=floor(this.day)-1;
  let rain=[d%4===0&&!(this.storm&&d>=56&&d<=71)?16:0,d%4===2?16:0];
  this.Q=this.S.map((s,i)=>(s+rain[i]/2)/4);this.S=this.Q.map(q=>3*q);
  for(let tr of this.trees){
   let {x,y}=tr,{temp,wx,wy}=weather(x,y,d+.5,this.storm),east=(1+Math.tanh((x-80)/8))/2;
   let water=[east,1-east].reduce((s,h,k)=>s+h*(rain[k]/2+(.45-.05*k)*gauss(x-river(k,y),20)*this.Q[k]),0);
   tr.M=max(0,min(30,tr.M+water)-1-.06*max(0,temp)-.05*hypot(wx,wy));
   tr.fr.forEach((f,i)=>{
    if(f.skip||f.g===100){delete f.skip;return}
    let g=min(100,f.g+max(0,min(25,temp)-5));
    if(f.g<40&&g>=20&&temp<4){tr.fr[i]=fresh(0,0,0,f.L);return}
    f.b=min(1,f.b+min(1,tr.M/12)*max(0,g-max(40,f.g))/60);f.g=g;
    if(g===100&&f.b<.30){tr.fr[i]=fresh(0,0,0,f.L);return}
    let w=weather(x,y,this.day-1/600,this.storm);this.fall(tr,i,hypot(w.wx,w.wy));
    delete tr.fr[i].skip;
   })
  }
 }
 age(){
  let tm=this.day, weatherAt=p=>weather(p.x,p.y,tm,this.storm);
  const old=(f,T,rate=1)=>f.g===100&&(f.a+=rate*2**((T-15)/10)/600)>=f.L;
  this.ground=this.ground.filter(q=>!old(q.f,weatherAt(q).temp,3));
  if(this.hand&&old(this.hand,weatherAt(this.p).temp)){this.hand=null;this.note('手里的果实腐烂了')}
  this.store=this.store.filter(f=>!old(f,weatherAt(home).temp,.5));
  for(let tr of this.trees){
   let {temp,wx,wy}=weatherAt(tr);
   tr.fr.forEach((f,i)=>{if(old(f,temp))this.release(tr,i);else this.fall(tr,i,hypot(wx,wy))})
  }
 }
 move(a){
  const {x,y}=this.p,v=this.v,h=height(x,y),{wx,wy}=this.wind;
  let dx=0,dy=0;
  if(a){let d=max(.001,dist(this.p,a));dx=(a.x-x)/d;dy=(a.y-y)/d}
  const slope=max(0,-2*(x-80)*h/225*dx+24*(y-72)/169*gauss(x-80,15)*gauss(y-72,13)*dy);
  let k=.001*hypot(wx-v.x,wy-v.y);
  v.x+=.2*(2*dx/(1+slope)-v.x)+k*(wx-v.x);
  v.y+=.2*(2*dy/(1+slope)-v.y)+k*(wy-v.y);
  let X=clamp(x+.1*v.x,0,160),Y=clamp(y+.1*v.y,0,120);
  if(!a||!X||X===160)v.x=0;if(!a||!Y||Y===120)v.y=0;
  this.p={x:X,y:Y};this.e-=1/600+hypot(X-x,Y-y)/24+max(0,height(X,Y)-h)/12;
  if(this.t%5===0){this.track.push([X,Y]);if(this.track.length>55)this.track.shift()}
 }
 recon(){
  const p=this.p;
  let seen=false;
  for(const tr of [...this.trees,home]){
   const d=dist(p,tr);if(d>12)continue;
   const cave=tr===home;
   let m=this.mem.find(q=>dist(q,tr)<.1);
   if(!m){m={x:tr.x,y:tr.y,cave,desc:'仅轮廓',num:this.mem.length+1};this.mem.push(m);seen=true}
   m.last=this.t;
   if(cave?this.inside:d<=3){
    if(m.at==null)seen=true;
    const fs=cave?this.store:[...tr.fr,...this.ground.filter(q=>dist(q,tr)<.1).map(q=>q.f)];
    m.desc=cave?'架上 '+fs.length+' 颗':fs.map(looks).join(' / ');
    let f=fs.slice().sort((a,b)=>tone(b)-tone(a))[0];m.r=f?tone(f):0;m.b=f?size(f):0;m.at=this.t;
   }
  }
  return seen;
 }
 options(roll=true){
  let choices=[],p=this.p;
  const add=(kind,name,q=null,f=null,remember=false,cave=false,src=null)=>{
   let d=q?dist(p,q):0;
   const eat=['eat','meal'].includes(kind);
   let a={kind,name,q:q?{x:q.x,y:q.y}:null,f,src,raw:[1-this.e/12,+eat,f?tone(f):q?.r||0,f?size(f):q?.b||0,d/24,+remember,+(cave||(!d&&this.inside))]};
   choices.push(a)
  };
  if(!this.hand){
   const offer=(q,f,src)=>{
    if(dist(p,q)>3||!food(f))return;
    const s=looks(f)+(src==='ground'?'落果':'');
    add('meal','采食'+s,q,f,false,false,src);
    if(f.g===100)add('pick','携带'+s,q,f,false,false,src)
   };
   for(let tr of this.trees)for(let f of tr.fr)offer(tr,f,tr);
   for(let g of this.ground)offer(g,g.f,'ground');
  }else{
   add('eat','吃手中果',null,this.hand);
   if(dist(p,home)<=1.5&&this.store.length<3)add('save','存入岩棚',null,this.hand)
  }
  if(dist(p,home)<=1.5&&!this.hand)this.store.forEach((f,j)=>add('take','取出果实 '+(j+1),null,f));
  for(let m of this.mem){
   let d=dist(m,p);
   if(d>(m.cave?1.5:3))add('visit',(m.cave?'前往岩棚':(d>12?'回访':'靠近')+'树 '+m.num),m,null,m.at!=null,m.cave)
  }
  const angle=(roll?this.moves():0.5)*TAU;
  add('roam','探索周围',{x:clamp(p.x+cos(angle)*17,0,160),y:clamp(p.y+sin(angle)*17,0,120)});
  add('rest',this.inside?'棚内休息':'原地休息');
  return choices;
 }
 capture(){
  return structuredClone({t:this.t,p:this.p,e:this.e,v:this.v,trees:this.trees,store:this.store,hand:this.hand,mem:this.mem,ground:this.ground,Q:this.Q,track:this.track,wind:this.wind,inside:this.inside,count:this.count,events:this.events});
 }
 decide(){
  if(this.end)return;
  const choices=this.options(),brain=this.mind.score(choices,this.policy==='mean');
  let a=choices[brain.rank[0].i];
  this.active={a,t:this.t,e:this.e,brain,goal:a.q,snap:this.capture(),stage:'准备',elapsed:0};
 }
 manual(kind,target,idx=0){
  if(this.end)return false;
  let a=kind==='walk'?{kind,name:'自由移动',q:target}:kind==='drop'&&this.hand?{kind,name:'放下果实',f:this.hand}:this.options(false).filter(a=>a.kind===kind)[idx];
  if(!a)return false;
  if(this.active?.manual&&this.active.stage==='操作')return false;
  if(this.active&&!this.active.manual&&this.active.t<this.t)this.note('手动接管，当前决策不训练');
  this.active={a,t:this.t,e:this.e,manual:true,stage:'准备',elapsed:0};return true
 }
 finish(msg){
  let u=this.active;
  if(!u)return;
  const y=this.e-u.e;
  if(!u.manual){
   u.feedback=this.mind.learn(u.brain.rank[0],y);
   u.until=this.t;u.outcome=msg;this.hist.push(u);
  }
  this.note((u.manual?'手动 · ':'')+(msg||u.a.name)+'  '+(y>=0?'+':'')+y.toFixed(2));
  this.active=null;
 }
 interact(a){
  const p=this.p,f=a.f,kind=a.kind;
  let eat=false;
  if(kind==='pick'||kind==='meal'){
   if(dist(p,a.q)>1.5||this.hand)return false;
   if(a.src==='ground'){
    const j=this.ground.findIndex(g=>g.f===f);
    if(j===-1)return false;this.ground.splice(j,1);
   }else{
    const j=a.src.fr.indexOf(f);if(j===-1)return false;this.release(a.src,j)
   }
   if(kind==='pick'){if(f.g<100)return false;this.hand=f}else eat=true;
   this.count++;
  }else if(kind==='take'){
   let j=this.store.indexOf(f);
   if(dist(p,home)>1.5||j===-1||this.hand)return false;
   this.hand=this.store.splice(j,1)[0];
  }else{
   if(!f||this.hand!==f)return false;
   if(kind==='drop')this.ground.push({...p,f});
   if(kind==='save'){
    if(dist(p,home)>1.5||this.store.length>=3)return false;
    this.store.push(f)
   }
   if(kind==='eat')eat=true;
   this.hand=null
  }
  if(eat)this.e=min(12,this.e+6*f.b*(f.g===100?min(1,2*(1-f.a/f.L)):(f.g-40)/60));
  return true
 }
 step(manual=false){
  if(this.end)return;
  if(!this.active){
   if(manual)this.manual('rest');else this.decide()
  }
  const u=this.active,a=u.a,k=a.kind;
  let done=false,reason='',act=false;
  const walk=['visit','roam','walk'].includes(k);
  const threshold=walk?.33:1.18;
  if(a.q&&dist(this.p,a.q)>threshold&&u.stage!=='操作'&&this.t-u.t<1200){
   u.stage='移动';this.move(a.q)
  }else if(hypot(this.v.x,this.v.y)>0){
   u.stage='停稳';this.move(null);done=walk;
  }else if(walk||k==='rest'){
   this.e-=1/(this.inside?2400:600);u.stage='静息';
   done=walk||++u.elapsed>=300;
  }else{
   u.stage='操作';
   let [duration,cost]=({pick:[40,.8],meal:[50,1],eat:[10,.2]})[k]||[10,1/60];
   this.e-=cost/duration;act=++u.elapsed>=duration;
  }
  if(this.e<1e-10){
   this.t++;this.e=0;this.end='体力耗尽';this.finish('体力耗尽');return
  }
  this.age();
  if(act){
   done=true;if(!this.interact(a))reason='目标已失效'
  }
  this.t++;
  if(this.t%600===0)this.season();
  if(this.recon()&&k==='roam'&&!done)u.a.q={...this.p};
  if(this.t>=57600)this.end=this.start?'练习完成':'平安度过两冬';
  if(done||this.end){
   this.finish(reason);if(!manual)this.decide()
  }
 }
}
if(typeof module!=='undefined')module.exports={World,Mind,weather,home,dist,height,encode};
