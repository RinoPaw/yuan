"use strict";

// Pure finite fixture. No random draws, simulator, input files or repository state.
const K=4;
function check(ok,msg){if(!ok) throw Error(msg);}
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const base=(survival, q, rate, use)=>({survival,q,rate,use});
const rules={
  exit:[base(2,[4],[2],[4]),base(4,[4],[2],[4])],
  promotion:[base(4,[4],[1],[4]),base(4,[4],[2],[4])],
  later_use:[base(4,[4],[2],[2]),base(4,[4],[2],[4])],
  new_support:[base(4,[2,2],[2,0],[4,4]),base(4,[2,2],[2,2],[4,4])],
  replacement:[base(4,[2,2],[2,0],[4,4]),base(4,[2,2],[0,2],[4,4])],
  changed_offer:[base(4,[2,2],[4,0],[4,4]),base(4,[4,0],[4,0],[4,4])]
};

function ledger(r){
  const rows=[];
  for(let v=0;v<K;v++) for(let q=0;q<K;q++) for(let a=0;a<K;a++) for(let u=0;u<K;u++){
    const id=[v,q,a,u].join(":");
    const alive=v<r.survival;
    const key=r.q.findIndex((_,k)=>q<r.q.slice(0,k+1).reduce((x,y)=>x+y,0));
    const tickets=[{t:1, kind:"presence", alive}];
    if(alive){
      const born=a<r.rate[key];
      tickets.push({t:2, kind:"offer", key, guard:r.rate[key]>0, accepted:born, token:born?id+":born":null});
      if(born) tickets.push({t:3, kind:"use", token:id+":born", accepted:u<r.use[key]});
    }
    rows.push({id,tickets});
  }
  return rows;
}
function counts(rows){
  let alive=0,birth=0,use=0;
  check(rows.length===K**4,"incomplete planned denominator");
  const seen=new Set();
  for(const {id,tickets} of rows){
    check(/^[0-3]:[0-3]:[0-3]:[0-3]$/.test(id),"invalid planned root");
    check(!seen.has(id),"duplicate root");seen.add(id);
    const sorted=[...tickets].sort((a,b)=>a.t-b.t);
    for(let i=1;i<sorted.length;i++) check(sorted[i].t>sorted[i-1].t,"duplicate or unordered ticket identity");
    check(sorted[0]?.kind==="presence","missing presence");
    const present=sorted[0].alive;
    if(!present){check(sorted.length===1,"offer on absent target");continue;}
    alive++;
    const o=sorted[1];
    check(o?.kind==="offer"&&typeof o.guard==="boolean","missing offer/accept record");
    check(o.guard||!o.accepted,"acceptance contradicts guard");
    if(!o.accepted){check(o.token===null&&sorted.length===2,"unexpected continuation");continue;}
    check(o.token===id+":born","invalid birth provenance");
    birth++;
    const l=sorted[2];
    check(sorted.length===3&&l?.kind==="use"&&l.token===o.token,"unresolved same-instance use");
    if(l.accepted) use++;
  }
  return [alive,birth,use];
}

function rank([a,b],e,{certified=true,matched=true,complete=true}={}){
  // The declared finite oracle gives exact offered support and transition
  // probabilities. A finite observed run never supplies a zero certificate.
  if(!matched||!complete||!certified) return "UNRESOLVED";
  if(!eq(a.q,b.q))return "CHANGED_OFFER";
  if(a.survival!==b.survival && a.survival*b.survival===0) return "NO_COMMON_OPPORTUNITY";
  const m=[];
  if(a.survival!==b.survival)m.push("EXIT");
  const pos=a.rate.some((v,i)=>a.q[i]>0&&v>0&&b.rate[i]>0&&v!==b.rate[i]);
  const gained=a.rate.some((v,i)=>a.q[i]>0&&v===0&&b.rate[i]>0);
  const lost=a.rate.some((v,i)=>a.q[i]>0&&v>0&&b.rate[i]===0);
  if(pos)m.push("NONZERO_ACCEPTANCE_SHIFT");
  if(gained)m.push("SUPPORT_GAIN");
  if(lost)m.push("SUPPORT_LOSS");
  if(a.use.some((v,i)=>a.q[i]>0&&a.rate[i]>0&&b.rate[i]>0&&v!==b.use[i]))m.push("LATER_USE");
  if(e[1][1]>e[0][1])m.push("NET_BIRTH_INCREASE");
  return m;
}

const labels={
 exit:["EXIT","NET_BIRTH_INCREASE"],promotion:["NONZERO_ACCEPTANCE_SHIFT","NET_BIRTH_INCREASE"],
 later_use:["LATER_USE"],new_support:["SUPPORT_GAIN","NET_BIRTH_INCREASE"],
 replacement:["SUPPORT_GAIN","SUPPORT_LOSS"],changed_offer:"CHANGED_OFFER"
};
for(const [name,pair] of Object.entries(rules)){
  const rows=pair.map(ledger), e=rows.map(counts);
  check(eq(e,rows.map(l=>counts([...l].reverse().map(r=>({...r,tickets:[...r.tickets].reverse()}))))),"serialization invariant");
  check(eq(rank(pair,e),labels[name]),name);
  if(["exit","promotion","later_use","new_support"].includes(name))check(eq(e.map(r=>r[2]),[64,128]),"same W");
  if(name==="later_use"||name==="replacement")check(e[0][1]===e[1][1],"birth unchanged");
  console.log(name,JSON.stringify(e),JSON.stringify(labels[name]));
}
const p=rules.new_support,e=p.map(ledger).map(counts);
for(const k of ["certified","matched","complete"])check(rank(p,e,{[k]:false})==="UNRESOLVED",k);

function mustStop(mutate,msg){
  const z=ledger(p[1]);
  mutate(z);
  let stopped=false;
  try{counts(z);}catch(err){stopped=err.message===msg;}
  check(stopped,msg);
}
mustStop(z=>{z.find(r=>r.tickets.length===3).tickets[2].token="old";},"unresolved same-instance use");
mustStop(z=>{z.find(r=>r.tickets.length===3).tickets.pop();},"unresolved same-instance use");

const step=(s,k,arm)=>{
  const z={...s};
  if(k==="exit"&&arm===0)z.y=false;
  if(k==="loss"&&arm<2)z.x=false;
  return z;
};
// Two physically distinct imposed orders can land in the same sufficient pre-offer state.
// The order invariance is about the next matched opportunity, not first-hit labels.
function order(ks){
  const arms=[];
  for(let arm=0;arm<3;arm++){
    let s={y:true,x:true}, first=null;
    for(const k of ks){
      const n=step(s,k,arm);if(first===null&&!eq(s,n))first=k;s=n;
    }
    arms.push({s,first,w:s.y?(s.x?4:2):0});
  }
  return arms;
}
const o1=order(["exit","loss"]),o2=order(["loss","exit"]);
check(eq(o1.map(z=>z.w),[0,2,4])&&eq(o1.map(z=>z.s),o2.map(z=>z.s)),"tested physical swap");
check(o1[0].first==="exit"&&o2[0].first==="loss","first event must change");
// If a swap changes the matched pre-offer state, the effect cannot be invariant by decree.
function firstOffer(ks) {
  let s={y:true,x:true};
  for(const k of ks){
    if(k==="offer")return s.y?(s.x?4:2):0;
    s=step(s,k,1);
  }
}
check(firstOffer(["loss","offer"])!==firstOffer(["offer","loss"]),"noncommuting swap");
// Selection: removing two high types can shift all pooled stage ratios
// even though within-type acceptance and use are untouched.
mustStop(z=>{z.pop();},"incomplete planned denominator");
const types=[...Array(4).fill([true,true]),[true,false],[true,false],[false,false],[false,false]];
const typeCounts=(mask)=>[mask.length,mask.filter(i=>types[i][0]).length,mask.filter(i=>types[i][1]).length];
check(eq(typeCounts([0,1,2,3,4,5,6,7]),[8,6,4]),"selected baseline");
check(eq(typeCounts([2,3,4,5,6,7]),[6,4,2]),"pure exit, changed pooled ratios");
check([.5,.625,.75,.875].every(u=>(u<.25)===(u<0)),"finite rejection cannot certify zero");
// A history, an immediate cue, and an external clock are interchangeable
// on the declared diagonal only; certified cross-support is an extra premise.
const diagonals=[[0,0,0],[1,1,1]], orthogonal=[[1,0,0],[0,1,0],[0,0,1]];
check(diagonals.every(row=>row.every(x=>x===row[0]))&&orthogonal.every(row=>row.filter(Boolean).length===1),"clock alias");
// Full event-string probabilities (exit, offered+rejected, born+used):
// conceal the paired pre-offer type, not any of the three tickets.
function projected(e,b){
   const counts=[0,0,0];
   for(const h of [0,1])for(let x=0;x<2;x++)for(let k=0;k<2;k++){
      counts[x<e[h]?0:k<b[h]?2:1]++;
   }
   return counts;
}
check(eq(projected([1,1],[2,0]),[4,2,2]),"mixture baseline");
check(eq(projected([0,1],[2,0]),[2,2,4]),"pure protection mixture");
check(eq(projected([1,0],[2,1]),[2,2,4]),"mixed mechanism, same complete untyped tape");

// An extra key can preempt an old key without replacing its local support.
function singleFuel(order,added){
   return order.find(k=>k===0||added) ?? null;
}
check(singleFuel([1,0],true)===1 && singleFuel([1,0],false)===0
      && singleFuel([0,1],true)===0 && singleFuel([0,1],false)===0,"single fuel preemption");
console.log("all fixtures passed (including missing evidence, wrong instance, serialization, commuting/noncommuting order)");
