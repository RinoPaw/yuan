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
