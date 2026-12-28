'use strict';
const fs=require('node:fs'),assert=require('node:assert/strict'),D=require('./data.js'),M=require('./engine.js');
const raw=fs.readFileSync(__dirname+'/engine.js','utf8');
// Expose private constructors from the saved browser code. For fixed bases
// suppress only birth and pruning. Fitting, scoring and recall remain unchanged.
const source=raw.replace('for(let k=3;k<11;k++){','if(!this.o.fixed)for(let k=3;k<11;k++){')
 .replace('return {Run,names','return {Crew,Neural,Yuan,newMap,unpack,encounter,Run,names');
const mod={};Function('module',source)(mod);
const {Crew,Neural,Yuan,newMap,unpack,encounter}=mod.exports;
for(const engine of [M,mod.exports]){
  const parts=[96,96,...Array(12).fill(24)];
  let end=0;
  engine.ends.splice(0,engine.ends.length,...parts.map(v=>end+=v));
  engine.setRevisitAfter(192);
}
const policies=['yuan','nomem','no_prune','fixed11','fixed11off','given5','batch13','batch29','now29'];
function driver(key,map){
 if(key.startsWith('batch')||key==='now29'){
   const width=key==='batch13'?3:7;
   return new Crew(new Neural({width,mode:key==='now29'?'now':'batch'},D.weights[width][map%8]));
 }
 const fixed=key.startsWith('fixed')?11:key==='given5'?5:0;
 const m=new Yuan({fixed,prune:key!=='no_prune',memory:key!=='nomem'&&key!=='fixed11off'});
 if(fixed)m.m={g:Array.from({length:fixed},(_,j)=>j),w:Array(fixed).fill(0)};
 return new Crew(m);
}
const old=Array.from({length:8},(_,i)=>i);
const fresh=Array.from({length:256},(_,i)=>261224+i);
const out=[];
for(const map of [...old,...fresh]){
 const tape=map<8?unpack(D.maps[map]):newMap(map);
 const q=Object.fromEntries(policies.map(k=>[k,driver(k,map)]));
 const rows=policies.map(k=>({set:map<8?'demo':'fresh',map:map<8?'0'+(map+1):map,init:map%8,method:k,total:0,firstA:0,firstB:0,back:0,backA:0,backB:0,backEarly:0,backLater:0,n:0,grow:0,prune:0,recall:0,backRecall:0,graphChangesOnReturnRecall:0}));
 for(let t=1;t<=480;t++){
  const e=encounter(tape,t);
  for(const r of rows){
    const a=q[r.method],z=a.commit(e,a.plan(e));
    const net=a.last.net;
    r.total+=net;
    if(t<=96)r.firstA+=net;
    else if(t<=192)r.firstB+=net;
    else{r.back+=net;r[Math.floor((t-193)/24)%2?'backB':'backA']+=net;r[(t-193)%24<12?'backEarly':'backLater']+=net}
    if(z&&['grow','prune','recall'].includes(z.op)){
      r[z.op]++;
      if(z.op==='recall'&&t>192){r.backRecall++;if(z.before.g.join()!==z.after.g.join())r.graphChangesOnReturnRecall++}
    }
    r.n=a.count;
  }
 }
 if(map<8||map===fresh[0]||map===fresh.at(-1)){
   for(const [key,mode,width] of [['yuan','batch',3],['nomem','batch',7],['no_prune','now',7]]){
     const g=new M.Run({map,mode,width,prune:key!=='no_prune',memory:key!=='nomem'},D).at(480);
     const nn=mode==='now'?'now29':width===3?'batch13':'batch29';
     for(const col of ['total','back']){
       assert.equal(g.yy[col],q[key][col]);assert.equal(g.nn[col],q[nn][col]);
     }
   }
 }
 if(map===0){assert.equal(q.yuan.total.toFixed(2),'2548.69');assert.equal(q.batch13.total.toFixed(2),'2598.22')}
 out.push(...rows);
 if(map===7||map%32===0)console.log('checked through',map);
}
const keys=Object.keys(out[0]);
fs.writeFileSync(__dirname+'/scores.csv',[keys.join(','),...out.map(r=>keys.map(k=>r[k]).join(','))].join('\n')+'\n');
console.log('cases',out.length);
