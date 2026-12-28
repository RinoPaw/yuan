'use strict';
// The decision core is copied from Yuan Valley v1.1. The experimental agent combines copies of that core.
const {max,min,floor,ceil,abs,hypot,sin,cos,sqrt,round,exp}=Math,TAU=2*Math.PI;
const clamp=(n,lo=0,hi=1)=>max(lo,min(hi,n)),dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0);
function rng(seed){
 let x=seed>>>0;
 return ()=>{x=(x+0x6D2B79F5)>>>0; let t=Math.imul(x^(x>>>15),1|x); t=t+Math.imul(t^(t>>>7),61|t)^t;return ((t^(t>>>14))>>>0)/4294967296};
}

const rawNames=['潮向','晶色','晶量','流阻'];
function makeCore(interactions){
 const edges=[[],[0],[1],[2],[3]];
 if(interactions)for(let i=0;i<4;i++)for(let j=i+1;j<4;j++)edges.push([i,j]);
 const terms=edges.map(e=>e.map(i=>rawNames[i]).join(' × ')||'常量');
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

 return {Mind,terms,edges}
}
const Full=makeCore(true),Basic=makeCore(false);
const DAYS=24,TRIPS=3,LENGTH=DAYS*TRIPS,LEG=8*TRIPS;
const names=['月湾','松屿','霞礁'];
const regions=['翡翠湾','暮金海','极光港'];
const modes=['共振潮','晴海','逆流潮'];
const methods=['阿原','固定规则','线性学习','表格学习','二阶贪心','换海清空','小型神经网络','常驻二阶','折扣二阶','无重启混合','你'];
const colors=['#016b56','#b56617','#4269b5','#8452a9','#507281','#965872','#8153a7','#247d94','#9a603b','#898364','#d85041'];
const code=['芽','规','线','表','贪','清','网','原','折','混','你'];
const goals=[450,360,420],targets=[150,300,450];
const place=(region,j)=>[names,['砂湾','枫岬','赤礁'],['雪湾','雾松','冰礁']][region][j];
function scenario(seed,mode,i){
 // Independent stream per crossing. An action never changes another crew’s opportunities.
 const r=rng((seed^Math.imul(i+1,0xd1b54a35))>>>0);
 const tide=r()<.5?1:-1,region=floor(i/LEG),phase=i%TRIPS;
 let p=rng(seed^0x79f587b3)()<.5?1:-1;
 if(mode===2&&i>=LENGTH/2)p*=-1;
 const a=r()<.5?1:-1,signs=[a,-a,r()<.5?1:-1];
 for(let j=2;j>0;j--){const k=floor(r()*(j+1));[signs[j],signs[k]]=[signs[k],signs[j]]}
 const choices=signs.map((h,j)=>{
  const sample=()=>{const u=r();return region===0?floor(3*u)-1:region===1?(u<.12?-1:u<.48?0:1):(u<.52?-1:u<.88?0:1)};
  const size=sample(),drag=sample();
  return {name:place(region,j),raw:[tide,h,size,drag],isle:j};
 });
 const noise=choices.map(()=>round(10*(r()+r()+r()-1.5))/10);
 return {i,tide,region,phase,choices,noise,p,mode};
}
function harvest(s,j){
 const [t,h,m,d]=s.choices[j].raw;
 return round(10*(4+1.6*m-d+(s.mode===1?0:2.8*t*h*s.p)+s.noise[j]))/10;
}
// Online comparison, one hidden tanh layer, scalar value, Adam and experience replay.
class Net {
 constructor(rand){
  this.r=rand;this.w=Float64Array.from({length:97},(_,i)=>i===96||i%6===4?0:(rand()-.5)*1.08);
  this.m=new Float64Array(97);this.v=new Float64Array(97);this.g=new Float64Array(97);
  this.h=new Float64Array(16);this.data=[];this.n=0
 }
 predict(x){
  const {w,h}=this;let y=w[96];
  for(let j=0;j<16;j++){
   const i=j*6;
   h[j]=Math.tanh(w[i]*x[0]+w[i+1]*x[1]+w[i+2]*x[2]+w[i+3]*x[3]+w[i+4]);
   y+=h[j]*w[i+5]
  }
  return y
 }
 choose(options){
  if(this.r()<.12)return floor(this.r()*3);
  let scores=options.map(c=>this.predict(c.raw));
  return scores.indexOf(max(...scores))
 }
 add(x,y){
  this.data.push([x,y/5]);
  const {g,h,m,v,w,data}=this;
  for(let it=0;it<4;it++){
   g.fill(0);const N=min(16,data.length);
   for(let b=0;b<N;b++){
    const [a,z]=data[data.length<=16?b:floor(this.r()*data.length)],e=(this.predict(a)-z)/N;g[96]+=e;
    for(let j=0;j<16;j++){
     let i=6*j,dh=e*w[i+5]*(1-h[j]*h[j]);
     for(let k=0;k<4;k++)g[i+k]+=a[k]*dh;
     g[i+4]+=dh;g[i+5]+=e*h[j]
    }
   }
   this.n++;
   const lr=.025*sqrt(1-.999**this.n)/(1-.9**this.n);
   for(let i=0;i<w.length;i++){
    m[i]=.9*m[i]+.1*g[i];v[i]=.999*v[i]+.001*g[i]*g[i];w[i]-=lr*m[i]/(sqrt(v[i])+1e-8)
   }
  }
 }
}
// A bounded online mixture of regressors. No season labels, change times or unchosen feedback.
function features(x){return Full.edges.map(e=>e.reduce((v,j)=>v*x[j],1))}
class Adaptive{
 constructor(seed,hazard=.02){
  this.seed=seed;this.hazard=hazard;this.rand=rng(seed^0xedb92a);
  this.components=this.fresh(1);this.n=0;this.base=new Full.Mind(seed^0xeda57291)
 }
 fresh(p){return [Basic,Full].map(C=>({p:p/2,m:new C.Mind(this.seed),born:this.n||0}))}
 summary(){
  const mu=Full.edges.map(()=>0);let interaction=0,recent=0;
  for(const {p,m,born} of this.components){
   if(m.mu.length===mu.length)interaction+=p;
   if(born>0&&this.n-born<=5)recent+=p;
   m.mu.forEach((v,k)=>mu[k]+=p*v)
  }
  return {mu,interaction,recent}
 }
 plan(options){
  let u=this.rand(),item=this.components.at(-1);
  for(let x of this.components){u-=x.p;if(u<=0){item=x;break}}
  const m=item.m;m.rand=this.base.rand;
  const b=m.score(options,false),prior=this.summary();
  return {j:b.rank[0].i,b,prior,selected:item}
 }
 update(x,y){
  const v=features(x),all=this.components;
  if(this.hazard&&this.n){
   for(const a of all)a.p*=1-this.hazard;
   all.push(...this.fresh(this.hazard))
  }
  for(const a of all){
   const m=a.m,vec=v.slice(0,m.mu.length),mean=dot(m.mu,vec);
   let variance=1;
   for(let j=0;j<vec.length;j++)variance+=vec[j]*dot(m.P[j],vec);
   a.log=Math.log(a.p)-.5*(Math.log(variance)+(y-mean)**2/variance);
   m.learn({v:vec,mean},y)
  }
  all.sort((a,b)=>b.log-a.log);this.components=all.slice(0,8);
  let sum=0;for(let a of this.components){a.p=exp(a.log-all[0].log);sum+=a.p}
  for(let a of this.components)a.p/=sum;this.n++
 }
}
class Agent{
 constructor(id,seed){
  this.id=id;this.seed=seed;this.sum=0;this.history=[];
  if(id===0||id===9)this.mix=new Adaptive(seed,id===0?.02:0);
  if(id===6)this.net=new Net(rng(seed^0xf38fe7));this.table=new Map();this.reset(0)
 }
 reset(i){
  this.mind=new (this.id===2?Basic:Full).Mind((this.seed^0xeda57291^Math.imul(2137,i))>>>0);
  this.rand=rng((this.seed^0x67234)>>>0)
 }
 plan(options,i){
  if(this.mix)return this.mix.plan(options);
  if(this.id===6)return {j:this.net.choose(options)};
  if(this.id===5&&i>0&&i%LEG===0)this.reset(i);
  if([2,4,5,7,8].includes(this.id)){
   const b=this.mind.score(options,this.id===4);
   return {j:b.rank[0].i,b}
  }
  const values=options.map(({raw})=>{
   if(this.id===1)return 4+1.6*raw[2]-raw[3];
   const cell=this.table.get(raw.join(','));
   return cell?cell.v+sqrt(2*Math.log(i+2)/cell.n):Infinity
  });
  const best=values.map((v,k)=>v===max(...values)?k:-1).filter(k=>k>=0);
  return {j:best[floor(this.rand()*best.length)]}
 }
 update(plan,raw,y){
  if(this.id===6)this.net.add(raw,y);
  if(this.mix)this.mix.update(raw,y);
  else if(plan.b)this.mind.learn(plan.b.rank[0],y);
  if(this.id===8)for(const row of this.mind.P)for(let k=0;k<row.length;k++)row[k]/=.9;
  if(this.id===3){
   let k=raw.join(','),c=this.table.get(k)||{v:0,n:0};
   c.n++;c.v+=(y-c.v)/c.n;this.table.set(k,c)
  }
  this.sum=round(10*(this.sum+y))/10;
  this.history.push({j:plan.j,y,total:this.sum});
 }
}
function startRun(seed,mode,human=false){
 const agents=Array.from({length:human?11:10},(_,i)=>new Agent(i,seed));
 return {seed,mode,human,agents,i:0,logs:[],next:null}
}
function deal(g){
 if(g.next||g.i===LENGTH)return;
 const s=scenario(g.seed,g.mode,g.i);
 const plans=g.agents.map((a,id)=>id===10?{j:-1}:a.plan(s.choices,g.i));
 g.next={s,plans};
}
function commit(g,keep=true){
 const {s,plans}=g.next;
 if(g.human&&plans[10].j<0)throw Error('尚未选岛');
 const gains=plans.map(({j})=>harvest(s,j));
 g.agents.forEach((a,id)=>a.update(plans[id],s.choices[plans[id].j].raw,gains[id]));
 if(keep){
  const row=features(s.choices[plans[0].j].raw),post=g.agents[0].mix.summary(),prior=plans[0].prior;
  g.logs.push({s,chosen:plans.map(p=>p.j),gains,totals:g.agents.map(a=>a.sum),prior,post,before:dot(row,prior.mu),after:dot(row,post.mu)});
 }
 g.i++;g.next=null;
}
function runTrial(seed,mode){
 let g=startRun(seed,mode);
 while(g.i<LENGTH){deal(g);commit(g,false)}
 return g.agents.map(a=>[a.sum,a.history.slice(36,48).reduce((x,y)=>x+y.y,0),...[0,1,2].map(n=>a.history.slice(n*LEG,n*LEG+6).reduce((x,y)=>x+y.y,0))])
}
if(typeof module!=='undefined')module.exports={startRun,deal,commit,runTrial,harvest,scenario,methods,Full,Basic,targets,goals,Adaptive};

// Separate day planner. It accepts predicted values, public route costs and charge only.
const levels=['远航','风暴','经典'], skies=['晴','阴','暴雨'], maxPower=7;
const labels=['清晨','正午','傍晚'],round1=n=>round(n*10)/10;
const limits=[[134,135,155],[145,140,158]];
const fares=c=>c.raw[3]+2;
const emptyAction=()=>({j:-1,cost:0,boost:false,now:0,rest:true});
const armed=(j,boost,cost,value)=>({j,boost,cost,now:value*(boost?1.6:1)});
function voyage(seed=1,mode=2,level=0,human=false){
 const classic=level===2, ids=classic?[0,7,8,1,6,9,2,3,4,5]:[0,7,8,1,6];
 if(human)ids.push(10);
 const teams=ids.map(id=>Object.assign(new Agent(id,seed),{power:7,lamps:[0,0,0],lit:[false,false,false]}));
 const targets=classic?goals.map((_,k)=>goals[mode]*(k+1)/3):limits[level].map(v=>mode===1?round(v*.91):v);
 return {seed,mode,level,human,teams,classic,targets,i:0,logs:[],next:null}
}
function weather(g,i){
 const d=floor(i/3);
 if(g.classic)return 0;
 const offset=floor(rng((g.seed^Math.imul(d+11,5012))>>>0)()*3);
 return d===0?0:min(2,(d+offset+floor(d/8))%3+(g.level===1&&d%3===0?1:0));
}
function forecast(g,i){
 const s=scenario(g.seed,g.mode,i);
 if(g.level===1&&g.mode===2){
  const r=rng(g.seed^0x51be7);
  s.p=scenario(g.seed,0,i).p*(i>=20+floor(r()*10)&&i<45+floor(r()*12)?-1:1)
 }
 const {tide,phase,choices,region}=s;
 return {tide,phase,choices,region,i,sky:weather(g,i),s}
}
function scoreDay(values,costs,charge,classic){
 const memo=new Map();
 function next(t,b){
  if(t===values.length)return {best:{total:0},options:[]};
  const key=t*10+b;if(memo.has(key))return memo.get(key);
  const options=[];
  function include(a){
   const left=a.rest?min(maxPower,b+3):b-a.cost;
   const later=left<0?null:next(t+1,left).best;
   options.push({...a,left,later:later?.total??null,total:later?a.now+later.total:null,tail:later?.j!=null?later:null});
  }
  values[t].forEach((v,j)=>{
   include(armed(j,false,classic?0:costs[t][j],v));
   if(!classic)include(armed(j,true,costs[t][j]+2,v));
  });
  if(!classic&&b<maxPower&&(t<values.length-1||!options.some(a=>a.left>=0)))include(emptyAction());
  const legal=options.filter(a=>a.total!=null).sort((a,z)=>z.total-a.total||a.cost-z.cost||a.j-z.j);
  const result={options,best:legal[0]}; memo.set(key,result);return result
 }
 return next(0,charge)
}
const signature=x=>(x.m.mu.length===11?'交互':'线性')+' '+(x.born+1);
function mixtureSnapshot(mix){
 return mix.components.map(x=>({key:signature(x),p:x.p,n:x.m.n,born:x.born,mu:x.m.mu.slice(),P:x.m.P.map(r=>r.slice())}))
}
function routeFor(g,a,views){
 const all=views.flatMap(s=>s.choices);
 let b,prior,selected,alive,values,old;
 if(g.classic){
  old=a.plan(all,g.i);
  if(a.id!==0)return {...old,cost:0,boost:false};
  ({b,prior,selected}=old);
 }else if(a.id===0){
  ({b,prior,selected}=a.mix.plan(all))
 }else if(a.id===1){
  values=all.map(({raw:v})=>4+1.6*v[2]-v[3])
 }else if(a.id===6){
  const explore=a.net.r()<.12;
  values=all.map(c=>explore?8*a.net.r():5*a.net.predict(c.raw));
 }else b=a.mind.score(all,false);
 if(a.id===0)alive=mixtureSnapshot(a.mix);
 if(b){
  values=Array(all.length);
  b.rank.forEach(row=>values[row.i]=row.score)
 }
 const {options,best}=scoreDay(views.map((v,i)=>values.slice(i*3,i*3+3)),views.map(v=>v.choices.map(fares)),a.power,g.classic);
 let chosen=old?options[old.j]:best;
 if(b&&chosen.j>=0){const found=b.rank.find(x=>x.i===chosen.j);b={...b,rank:[found,...b.rank.filter(x=>x!==found)]}}
 return {...chosen,b,options,prior,alive,active:selected?signature(selected):null,values,charge:a.power}
}
function send(g){
 if(g.i>=LENGTH||g.next)return;
 const frame=forecast(g,g.i), count=g.classic?1:3-frame.phase;
 if(frame.phase===0)g.teams.forEach(a=>a.power=g.classic?7:7-frame.sky);
 const horizon=Array.from({length:count},(_,k)=>k?forecast(g,g.i+k):frame);
 // Explicitly exclude unrevealed noise, payoff signs and weather history.
 const views=horizon.map(({choices,tide,phase})=>({choices,tide,phase}));
 const plans=g.teams.map(a=>a.id===10?null:routeFor(g,a,views));
 g.next={frame,views,plans,pre:g.teams.map(crewState)};
}
function crewState(a){return {power:a.power,lamps:[...a.lamps],lit:[...a.lit],id:a.id,sum:a.sum}}
function humanPlan(g,j,boost=false){
 if(!g.human||!g.next||g.next.plans.at(-1))return false;
 const c=g.next.frame.choices[j],charge=g.teams.at(-1).power;
 if(j===-1){
  if(g.classic||charge>=7||g.next.frame.phase===2&&g.next.frame.choices.some(x=>fares(x)<=charge))return false;
  g.next.plans[g.teams.length-1]={...emptyAction(),charge,left:min(7,charge+3)};return true
 }
 if(!c)return false;
 if(g.classic)boost=false;
 const cost=g.classic?0:fares(c)+(boost?2:0);
 if(cost>charge)return false;
 g.next.plans[g.teams.length-1]={j,boost,cost,charge,left:charge-cost};return true
}
function landTrip(g,save=true){
 const {frame,plans,views,pre}=g.next;
 if(!plans.every(Boolean))throw Error('请先选择航线');
 const {s,region}=frame, receipts=[];
 g.teams.forEach((a,k)=>{
  const p=plans[k],j=p.j,base=p.rest?null:harvest(s,j);
  const delta=p.rest?0:round1(base*(p.boost?1.6:1));
  if(!g.classic)a.power=p.left;
  if(!p.rest){
   a.update(p,s.choices[j].raw,base);
   a.sum=round1(a.sum-base+delta);
   Object.assign(a.history.at(-1),{y:delta,total:a.sum});
  }else a.history.push({j:-1,y:0,total:a.sum});
  if(g.classic){
   a.lit=g.targets.map(t=>a.sum>=t)
  }else{
   a.lamps[region]=round1(a.lamps[region]+delta);
   if(a.lamps[region]>=g.targets[region])a.lit[region]=true
  }
  receipts.push({j,delta,base,boost:p.boost})
 });
 if(save){
  const main=plans[0],mix=g.teams[0].mix,mu=mix.summary().mu,vec=main.j<0?null:features(s.choices[main.j].raw);
  const before=vec?dot(vec,main.prior.mu):null,after=vec?dot(vec,mu):null;
  g.logs.push({frame,views,pre,main,person:g.human?plans.at(-1):null,receipts,before,after,post:mixtureSnapshot(mix),end:g.teams.map(crewState)})
 }
 g.i++;g.next=null
}
function race(seed=1,mode=2,level=0){
 const g=voyage(seed,mode,level);
 while(g.i<LENGTH){send(g);landTrip(g,false)}
 return g.teams.map(a=>[a.sum,...a.lamps,a.lit.filter(Boolean).length])
}
if(typeof module!=='undefined')module.exports={voyage,send,landTrip,humanPlan,scoreDay,race,features,harvest,forecast,scenario,limits,methods,runTrial};
