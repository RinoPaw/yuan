const {World,home,weather,dist}=require('./sim');
const assert=require('node:assert/strict');
const {performance}=require('node:perf_hooks')
const trace=g=>g.hist.map(u=>({x:u.brain.rank.map(r=>r.raw),z:u.brain.z,y:u.feedback.y,p:u.brain.rank.map(r=>r.score),after:u.feedback.after}))
function human(g,k,target,i=0){
 assert.ok(g.manual(k,target,i),k)
 while(g.active&&!g.end)g.step(true)
}
function oracle(storm){
 const g=new World(1,storm);let route=[];
 human(g,'meal');human(g,'walk',home);
 for(let d=0;d<96&&!g.end;d++){
  if(g.e<8.9&&g.trees[4].fr.some(f=>f.g===100&&f.a<3)){
   human(g,'walk',{x:138,y:22});
   assert.ok(!g.end)
   const i=g.options(false).filter(a=>a.kind==='meal').findIndex(a=>a.f.g===100&&a.f.a<3)
   if(i>=0){human(g,'meal',null,i);route.push(d)}
   human(g,'walk',home)
  }
  while(g.day<d+1&&!g.end)g.step(true)
 }
 assert.equal(g.end,'平安度过两冬');assert.equal(g.t,57600)
 console.log(JSON.stringify({privileged:true,storm,remaining:g.e,harvest:route,steps:g.t}))
}
if(process.argv[2]==='trace'){
 const g=new World(1);while(!g.end)g.step();console.log(JSON.stringify(trace(g)));process.exit(0);
}
const start=performance.now()
oracle(false);oracle(true);
console.log('Two privileged paths, engine only, ms',performance.now()-start)
let g=new World(1)
assert.equal(g.mem.length,1);assert.equal(g.mem[0].desc,'鲜熟 / 青果')
assert.equal(g.mind.n,0)
let no=new World(1);no.trees[2].fr[0].a=12;no.recon();assert.deepEqual(g.options(),no.options())
g.e=.005;human(g,'meal');assert.equal(g.end,'体力耗尽');assert.equal(g.e,0)
g=new World(1);human(g,'pick');assert.ok(g.hand);human(g,'walk',home);assert.ok(g.inside)
human(g,'save');assert.equal(g.store.length,1);assert.ok(!g.hand);
let e=g.e;human(g,'rest');assert.ok(Math.abs(e-g.e-.125)<1e-8)
human(g,'take');assert.equal(g.store.length,0);assert.ok(g.hand)
human(g,'drop');assert.ok(!g.hand);assert.equal(g.ground.length,1);human(g,'meal');assert.equal(g.ground.length,0)
g=new World();g.manual('rest');for(let i=0;i<600;i++)g.step(true);
assert.equal(g.trees[0].fr[0].g,100);assert.ok(g.trees[0].fr[1].g>70)
assert.equal(weather(83,45,51,true).temp,weather(83,45,51,false).temp)
assert.equal(weather(83,45,52,true).temp,weather(83,45,52,false).temp-18)
assert.ok(Math.abs(weather(80,72,73,true).wx-13.5)<1e-6)
for(const policy of ['sample','mean']){
 let days=[]
 for(let seed=1;seed<=20;seed++){
  const w=new World(seed,false,policy),r=new World(seed,false,policy);
  while(!w.end)w.step();
  while(!r.end){r.capture();r.options(false);for(let i=0;i<100;i++)r.step()}
  assert.equal(w.t,r.t);assert.deepEqual(w.mind.mu,r.mind.mu);assert.deepEqual(trace(w),trace(r))
  assert.equal(w.hist.length,w.mind.n)
  days.push(+w.day.toFixed(4))
 }
 console.log(policy,JSON.stringify(days))
}
console.log('PASS')
