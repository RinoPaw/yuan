'use strict';
// Same C0 dynamics. Only paired births, using data available after material
// selection but before querying the child's rule. No choice bit or saved RNG.
const fs=require('node:fs'),C=require('../static/c0.js'),assert=require('node:assert/strict');
const rows=[],seen=new Set(),pairs=new Set(),dev=new Set();
const key=(x,y)=>Math.min(x,y)+'.'+Math.max(x,y);
for(let j=0;j<56;j++){
 const seed=482001+j,split=j<32?'train':j<40?'validation':'test';
 const w=new C.World(16,seed,true).run(256*512);
 w.balance();
 for(const q of w.book){
  if(!q?.mate)continue;
  const a=w.book[q.parent].r,b=w.book[q.mate].r,k=key(a,b);
  if(split==='train')seen.add(k);
  if(split==='validation')dev.add(k);
  const newPair=split==='test'&&!seen.has(k)&&!dev.has(k);
  if(newPair)pairs.add(k);
  rows.push([split,seed,q.born,q.id,a,b,q.g,q.r,+newPair]);
 }
}
const path=__dirname+'/events.csv';
const header='split,seed,time,id,maker,partner,material,target,unseen';
fs.writeFileSync(path,header+'\n'+rows.map(r=>r.join(',')).join('\n')+'\n');
const blind=rows.filter(r=>r[8]);assert(blind.length>0);
console.log(rows.length,rows.filter(r=>r[0]==='train').length,rows.filter(r=>r[0]==='test').length,blind.length,pairs.size);
