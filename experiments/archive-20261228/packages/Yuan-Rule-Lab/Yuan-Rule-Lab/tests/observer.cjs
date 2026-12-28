'use strict';
// Exercise the actual browser training functions without invoking a browser.
const assert=require('node:assert/strict'),fs=require('node:fs'),crypto=require('node:crypto');
const path=require('node:path'),C=require('../static/c0.js');
const data=require('../data/observer.json');
const input=f=>fs.readFileSync(path.join(__dirname,'..',f),'utf8');
const js=input('static/study.js');
const train=js.slice(js.indexOf('function pathRule('),js.indexOf('const renderPath='));
const learner=Function('corpus','readRule',train+'\nreturn {search,infer,pathRule}')(Object.freeze({programs:data.programs}),C.read);
const model=learner.search(data.rows,data.programs);
assert.deepEqual(model,{...data.models,best:data.train.search.exact});
const records=input('research/events.csv');
assert.equal(crypto.createHash('sha256').update(records).digest('hex'),data.sha256);
const key=(a,b)=>Math.min(a,b)+'/'+Math.max(a,b),dev=new Set(),novel=new Set(),seeds=new Map();
const tests=input('research/predictions.csv').trim().split(/\r?\n/).slice(1);
const stats=()=>({n:0,search:0,gate:0,neural:0,fixed:0,copy:0});
const all=stats(),unseen=stats(),training=new Map();
let misses=0;
for(const row of records.trim().split(/\r?\n/).slice(1)){
 const [split,...items]=row.split(',');
 const [seed,t,id,a,b,g,y,flag]=items.map(Number);
 if(seeds.has(seed))assert.equal(split,seeds.get(seed));
 seeds.set(seed,split);
 const pair=key(a,b);
 assert.ok((C.pair(a,1)===g&&C.combine(a,b)===y)||(C.pair(a,0)===g&&C.combine(b,a)===y));
 if(split!=='test'){
  dev.add(pair);
  if(split==='train'){
   const k=[a,b,g,y].join(',');training.set(k,(training.get(k)||0)+1);
  }
  continue
 }
 assert.equal(+!dev.has(pair),flag);
 const line=tests[all.n].split(',').map(Number);
 assert.deepEqual(line.slice(0,4),[seed,id,flag,y]);
 const [, , , ,symbol,gate,neural,fixed,copy]=line;
 const q=[seed,id,a,b,g,y,neural,gate];
 assert.equal(learner.infer(model,q).word,symbol);
 assert.equal(learner.pathRule(a,b,data.programs[model.constant]),fixed);
 assert.equal(a,copy);
 if(flag){
  novel.add(pair);assert.deepEqual(data.questions[unseen.n],q);
  if(symbol!==y){
   misses++;assert.equal(C.pair(a,0),C.pair(a,1));assert.notEqual(C.combine(a,b),C.combine(b,a))
  }
 }
 for(const stat of (flag?[all,unseen]:[all])){
  stat.n++;
  for(const [name,p] of Object.entries({search:symbol,gate,neural,fixed,copy}))stat[name]+=+(p===y)
 }
}
assert.equal(training.size,data.rows.length);
for(const [a,b,g,y,n] of data.rows)assert.equal(training.get([a,b,g,y].join(',')),n);
assert.equal(tests.length,all.n);
assert.equal(seeds.size,56);assert.equal(novel.size,485);assert.equal(misses,8);
for(const [which,got] of [['test',all],['unseen',unseen]]){
 for(const [k,n] of Object.entries(got))assert.equal(n,k==='n'?data[which].n:data[which][k].exact);
}
console.log('PASS. Browser and Python match. Held-out events:',all,'New pairs:',unseen,'Eight ambiguous errors.');
