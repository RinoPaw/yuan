'use strict';
// node run.cjs --rows: full replay + paired records; node run.cjs: compact replay.
const assert = require('node:assert/strict');
function rng(key){
 let h=2166136261;for(const c of key)h=Math.imul(h^c.charCodeAt(0),16777619)>>>0;
 function word(){h=(h+0x6D2B79F5)>>>0;let t=Math.imul(h^(h>>>15),1|h);t^=t+Math.imul(t^(t>>>7),61|t);return (t^(t>>>14))>>>0}
 return {word,pick(n){let k;const cap=2**32-2**32%n;do{k=word()}while(k>=cap);return k%n}};
}
function shuffle(a,g){for(let i=a.length-1;i>0;--i){let j=g.pick(i+1);[a[i],a[j]]=[a[j],a[i]]}return a}
function tape(n,id){
 const k=3*n/8,key='yuan/LEO-20261220-1521/A2/dev/'+n+'/'+String(id).padStart(2,'0'),g=rng(key),p=rng(key+'/map');
 const init=shuffle(Array.from({length:n},(_,i)=>+(i<k)),g), sites=Array.from({length:n},(_,i)=>i);
 let map,tries=0; do{map=shuffle(sites.slice(),p);++tries}while(map.some((v,i)=>[1,n-1].includes(Math.abs(v-map[(i+1)%n]))));
 assert.equal(new Set(map).size,n);
 const T=128*n,ev=Array.from({length:T},()=>[g.pick(n),g.pick(2),g.word()/2**32]);
 return {init,map,ev,key,tries};
}
function energy(x,mode,pi){ // EQ (walls) deliberately independent of C (contacts).
 let s=0,n=x.length,m=n-1;
 if(mode==='EQ'){for(let i=0;i<n;i++)if(x[i]!==x[(i+1)&m])s++;return -s}
 if(mode==='C'){for(let i=0;i<n;i++)s+=x[i]*x[(i+1)&m];return 2*s}
 if(mode==='SCR'){for(let i=0;i<n;i++)s+=x[pi[i]]*x[pi[(i+1)&m]];return 2*s}
 return 0;
}
function obs(x){
 const n=x.length,m=n-1,K=3*n/8,B=n/8;let r=0,long=0,v=0;
 for(let i=0;i<n;i++){
  let a=0;for(let j=0;j<B;j++)a+=x[(i+j)&m];v+=(a-K*B/n)**2/n;
  if(x[i]&&!x[(i-1)&m]){r++;long+=x[(i+1)&m]*x[(i+2)&m]*x[(i+3)&m]}
 }
 const exp=r*Math.max(0,K-r)*Math.max(0,K-r-1)*Math.max(0,K-r-2)/((K-1)*(K-2)*(K-3));
 return {V:v,S:64/n*(long-exp)};
}
function simulate(t,mode,reference){
 const {ev,init,map}=t,n=init.length,m=n-1,K=3*n/8,x=init.slice(),flow=Array(n).fill(0);
 let score=energy(x,mode,map),V=0,S=0,samples=0,illegal=0,rejected=0,single=0,pair=0;
 const trace=new Uint8Array(ev.length);
 for(let k=0;k<ev.length;k++){
  const [i,duo,u]=ev[k],j=(i+1)&m,h=(i+2)&m,l=(i+3)&m;
  if(duo?(x[i]!==x[l] || x[j]!==x[h] || x[i]===x[j]):x[i]===x[j])illegal++;
  else{
   const d=x[i]-x[j]; x[i]^=1;x[j]^=1;if(duo){x[h]^=1;x[l]^=1}
   const next=energy(x,mode,map),ds=next-score,prob=Math.min(1,2**ds);
   assert.equal(prob/Math.min(1,2**(-ds)),2**ds); // inverse bond and symmetric proposal
   assert.equal(x[i]-x[j],-d); if(duo){assert.equal(x[h]-x[l],d);assert.equal(x[i],x[l]);assert.equal(x[j],x[h])}
   if(u<prob){
    score=next;trace[k]=1; if(duo){pair++;flow[h]-=d}else single++; flow[i]+=d;
    let mass=0;for(let b=0;b<n;b++){mass+=x[b];assert.equal(x[b]-init[b],flow[(b-1)&m]-flow[b])}assert.equal(mass,K);
   }else{rejected++;x[i]^=1;x[j]^=1;if(duo){x[h]^=1;x[l]^=1}}
  }
  if(reference)assert.equal(trace[k],reference[k],mode+' versus C acceptance, tick '+(k+1));
  if(k+1>ev.length/2 && (k+1)%(ev.length/32)===0){const o=obs(x);V+=o.V;S+=o.S;samples++}
 }
 assert.equal(illegal+rejected+single+pair,ev.length);assert.equal(samples,16);assert.equal(score,energy(x,mode,map));
 return {trace,row:{V:V/samples,S:S/samples,illegal,rejected,single,pair}};
}
function run(){
 const rows=[],summary=[];let ticks=0,accepted=0;
 for(const n of [64,128]){
  const series=[];
  for(let i=0;i<32;i++){
   const t=tape(n,i),row={n,key:t.key,mapTries:t.tries};let ref;
   for(const mode of ['C','EQ','SCR','Z']){const v=simulate(t,mode,mode==='EQ'?ref:null);if(mode==='C')ref=v.trace;row[mode]=v.row;ticks+=t.ev.length;accepted+=v.row.single+v.row.pair}
   rows.push(row);series.push(row);
  }
  const means={},stats={};for(const mode of ['C','EQ','SCR','Z']){means[mode]={};for(const q of ['V','S'])means[mode][q]=series.reduce((a,r)=>a+r[mode][q],0)/32}
  for(const mode of ['EQ','SCR','Z']){
   const delta=series.map(r=>({V:r.C.V-r[mode].V,S:r.C.S-r[mode].S}));
   stats[mode]={dV:means.C.V-means[mode].V,dS:means.C.S-means[mode].S,positiveS:delta.filter(d=>d.S>0).length,equivalentPairs:delta.filter(d=>Math.abs(d.V)<=.25&&Math.abs(d.S)<=.125).length};
  }
  const verdict=stats.EQ.equivalentPairs===32 || stats.SCR.equivalentPairs===32?'ELIMINATE_DISTINCT_C':'NO_SUPPORT_UNLESS_REGISTERED_SUPERIORITY';
  summary.push({n,pairs:series.length,means,stats,verdict});
 }
 return {ticks,accepted,checks:'PASS',summary,rows};
}
const out=run();if(!process.argv.includes('--rows'))delete out.rows;console.log(JSON.stringify(out,null,2));
