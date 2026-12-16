"use strict";
// Exact finite graph check of a measurement claim; no native engine or simulate.
const all=7;
const arcs=(m,x)=>(m>>(3*x))&all;
const S=(m,x,h)=>{
 let r=1<<x;
 for(let i=0;i<h;i++){
   let a=r;
   for(let k=0;k<3;k++)if(r&(1<<k))a|=arcs(m,k);
   r=a;
 }
 return r;
};
let edgeChecks=0, costChecks=0;
for(let m=0;m<512;m++){
 for(let x=0;x<3;x++)for(let y=0;y<3;y++)if(arcs(m,x)&(1<<y)){
   if(S(m,y,3)&~S(m,x,3))throw Error("violates transitivity");
   edgeChecks++;
   for(let h=0;h<4;h++){
     if(S(m,y,h)&~S(m,x,h+1))throw Error("started later without charging reference");
     costChecks++;
   }
 }
}
// x→y→z, no other edges. H=1 from y now reaches z, H=1 from x does not.
const G=(1<<1)|(1<<5);
if((S(G,1,1)&(1<<2))===0 || (S(G,0,1)&(1<<2))!==0 || (S(G,0,2)&(1<<2))===0)throw Error("head-start sanity");
// Equal abstract preparation cost and clock, but a fixed prewired mode can
// win the same legal one-step challenge. Budget match is necessary, not sufficient.
const start={energy:2,tick:0,flag:0};
const prep=(w,f)=>({...w,energy:w.energy-1,tick:w.tick+1,flag:f});
const run=(w)=>({accepted:w.flag===1&&w.energy>=1,law:"fixed-flag-guard"});
const left=prep(start,0),right=prep(start,1);
if(left.energy!==right.energy||left.tick!==right.tick||
   run(left).accepted||!run(right).accepted||run(left).law!==run(right).law)
  throw Error("known-rule mode-switch trap");
console.log("equal-budget fixed-guard trap passed");
console.log("512 graphs;",edgeChecks,"edge reachability implications;",costChecks,"paid-horizon implications; simple head-start example passed");
