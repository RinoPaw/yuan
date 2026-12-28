'use strict';
// Post hoc diagnostic. Do not use season labels for any action.
const fs=require('node:fs'),assert=require('node:assert/strict'),D=require('./data.js');
const code=fs.readFileSync(__dirname+'/engine.js','utf8');
const mod={};Function('module',code.replace('return {Run,names','return {Crew,Yuan,fit,newMap,unpack,encounter,Run,names'))(mod);
const {Crew,Yuan,fit,newMap,unpack,encounter,ends,region,setRevisitAfter}=mod.exports;
let end=0;ends.splice(0,ends.length,...[96,96,...Array(12).fill(24)].map(v=>end+=v));setRevisitAfter(192);
const observed=fs.readFileSync(__dirname+'/scores.csv','utf8').trim().split('\n').slice(1).map(v=>v.split(',')).filter(v=>v[3]==='yuan'&&v[0]==='fresh');
const out=[];
function duplicate(a){
 const b=new Crew(new Yuan({prune:true,memory:true}));
 Object.assign(b,structuredClone({...a,b:undefined}),{b:Object.assign(b.b,structuredClone(a.b))});
 return b
}
for(const row of observed){
 const map=+row[1],d=newMap(map);
 const a=new Crew(new Yuan({prune:true,memory:true}));
 let n=0;
 for(let t=1;t<=480;t++){
   const e=encounter(d,t),before=t>192&&a.b.samples.length===11?duplicate(a):null;
   const z=a.commit(e,a.plan(e));
   if(t<=192||z?.op!=='recall')continue;
   n++;
   const alt=before;alt.b.bank=[];
   const no=alt.commit(e,alt.plan(e));
   assert.equal(a.total,alt.total);assert.equal(a.count,alt.count);
   assert.notEqual(no.op,'recall');
   const cand=z.candidates.filter(r=>r.op!=='recall');
   let best=cand.reduce((v,w)=>v.cost<=w.cost?v:w);
   if(best.cost+.002>=cand[0].cost)best=cand[0];
   assert.deepEqual(alt.b.m,fit(best.b.g,a.b.old));
   const rep=duplicate(a);
   const r={map,t,season:region(t)-1,position:(t-193)%24+1,slot:z.slot,
     alternative:no.op,sameN:0,nextN:0,sameNet:0,nextNet:0,sameChoicesChanged:0,nextChoicesChanged:0};
   for(let k=t+1;k<=Math.min(480,t+12);k++){
     const x=encounter(d,k),u=rep.plan(x),v=alt.plan(x);
     const h=rep.commit(x,u),l=alt.commit(x,v);
     if(k<t+12)assert(!h&&!l);
     const tag=region(t)===region(k)?'same':'next';
     r[tag+'N']++;r[tag+'Net']+=rep.last.net-alt.last.net;
     r[tag+'ChoicesChanged']+=+(u.j!==v.j)
   }
   out.push(r);
 }
 assert.equal(a.total,+row[4]);assert.equal(n,+row[16]);
}
const keys=Object.keys(out[0]);
fs.writeFileSync(__dirname+'/recall.csv',[keys.join(','),...out.map(r=>keys.map(k=>r[k]).join(','))].join('\n')+'\n');
console.log('full run matched; return recall events',out.length);
