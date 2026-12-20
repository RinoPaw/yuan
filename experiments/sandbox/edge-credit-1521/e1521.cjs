"use strict";
// Standalone Node, no packages. Each stdout line is JSON (summary last).
const assert = require("node:assert/strict");
function rng(key) {
  let h=2166136261;
  for (const c of key) h=Math.imul(h^c.charCodeAt(0),16777619)>>>0;
  return n=>{
    const lim=2**32-2**32%n;
    for (;;) {
      h=(h+0x6D2B79F5)>>>0;
      let t=Math.imul(h^(h>>>15),1|h); t^=t+Math.imul(t^(t>>>7),61|t);
      let u=(t^(t>>>14))>>>0;
      if(u<lim)return u%n;
    }
  };
}
const sum=a=>a.reduce((x,y)=>x+y,0);
function shuffle(a,r){for(let i=a.length-1;i>0;i--){let j=r(i+1);[a[i],a[j]]=[a[j],a[i]]}}
function sample(N,seed) {
  const K=2*N,W=N/8,M=3*N/8, cap=128*N, key="yuan/LEO-20261220-1521/E/dev/"+N+"/"+seed+"/";
  const init=Array.from({length:N},(_,i)=>+(i<M));let ir=rng(key+"init");shuffle(init,ir);
  const signs=init.map(()=>ir(2)?1:-1);
  const row={N,seed};let quotas=null;
  for(const mode of ["E","Z","G","S"]){
    const x=init.slice(), credits=signs.slice(), flux=Array(N).fill(0);
    const r=rng(key+"proposal"),mix=rng(key+"mix"),pool=rng(key+"pool");
    let nc=[0,0],cross=0,tick=0,ill=0,blocked=0,saturated=0,shuffles=0,deltaCredit=0;
    while(tick<cap&&sum(nc)<K){
      const i=r(N),joint=r(2);tick++;
      if(mode==="S" && (tick-1)%8===0) {
        const before=sum(credits);shuffle(credits,mix);assert.equal(sum(credits),before);shuffles++;
      }
      if(quotas && nc[joint]===quotas[joint]){saturated++;continue}
      const b1=(i+1)%N,b2=(i+2)%N,b3=(i+3)%N;
      if(x[i]===x[b1] || (joint&&(x[i]!==x[b3]||x[b1]!==x[b2]))){ill++;continue}
      let bonds=joint?[i,b2]:[i],dirs=bonds.map(b=>x[b]?1:-1),ids=bonds;
      if(mode==="G") {
        const a=pool(N);ids=[a];if(joint){let b=pool(N-1);ids.push(b>=a?b+1:b)}
      }
      if(mode!=="Z" && !ids.every((b,j)=>credits[b]===dirs[j])){blocked++;continue}
      const before=x.slice();
      for(let j=0;j<bonds.length;j++){
        const b=bonds[j],d=dirs[j];x[b]^=1;x[(b+1)%N]^=1;flux[b]+=d;cross++;
        if(mode!=="Z"){credits[ids[j]]*=-1;deltaCredit-=2*d;assert.equal(credits[ids[j]],-d)}
      }
      for(let j=0;j<bonds.length;j++)assert.equal(x[bonds[j]]?1:-1,-dirs[j]);
      const back=x.slice();for (const b of bonds){back[b]^=1;back[(b+1)%N]^=1}
      assert.deepEqual(back,before);
      assert.equal(sum(x),M);assert.equal(sum(credits)-sum(signs),deltaCredit);
      assert(x.every((v,k)=>v-init[k]===flux[(k+N-1)%N]-flux[k]));
      if(mode==="E")assert(credits.every((v,k)=>signs[k]-v===2*flux[k]));
      nc[joint]++;
    }
    const complete=sum(nc)===K;
    assert.equal(sum(nc)+ill+blocked+saturated,tick);assert.equal(cross,nc[0]+2*nc[1]);
    if(mode==="E")quotas=nc.slice();else if(complete)assert.deepEqual(nc,quotas);
    let sq=0;
    for(let i=0;i<N;i++){let d=0;for(let j=0;j<W;j++)d+=x[(i+j)%N]-init[(i+j)%N];sq+=d*d}
    row[mode]={tick,single:nc[0],joint:nc[1],ill,blocked,saturated,shuffles,cross,D:complete?sq/N:null};
  }
  return row;
}
function stats(d){const mu=sum(d)/d.length,se=Math.sqrt(sum(d.map(x=>(x-mu)**2))/(d.length*(d.length-1)));
 return {mean:mu,positive:d.filter(x=>x>0).length,ci90:[mu-1.695519*se,mu+1.695519*se],ci95:[mu-2.039513*se,mu+2.039513*se]};}
function main(){let scales=[];
 for(const N of [64,128]){
   const rows=Array.from({length:32},(_,i)=>sample(N,i));for(const row of rows)console.log(JSON.stringify(row));
   const modes=["E","Z","G","S"];
   const complete=rows.every(r=>modes.every(m=>r[m].D!==null));
   const traffic=Object.fromEntries(modes.map(m=>[m,["single","joint","cross","tick"].map(k=>sum(rows.map(r=>r[m][k])))]));
   const contrasts={},verdict={N,complete,traffic,contrasts};
   if(complete){for(const [a,b] of [["Z","E"],["G","E"],["S","E"],["G","Z"],["S","Z"]]){
     const c=stats(rows.map(r=>r[a].D-r[b].D));c.pass=b==="E"?c.mean>=.25&&c.positive>=24&&c.ci95[0]>0:c.ci90[0]>=-.25&&c.ci90[1]<=.25;
     contrasts[a+"-"+b]=c;
   }}
   scales.push(verdict);
 }
 console.log(JSON.stringify({scales,decision:scales.every(s=>s.complete&&Object.values(s.contrasts).every(c=>c.pass))?"RETAIN_DEV":"ELIMINATE_DEV",accounting:"PASS"}));
}
if(require.main===module)main();
