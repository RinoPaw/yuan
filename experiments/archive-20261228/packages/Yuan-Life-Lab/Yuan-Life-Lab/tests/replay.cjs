'use strict';
// Run from lab root using Node 20+.
const assert=require('node:assert/strict'),crypto=require('node:crypto');
global.C0=require('../static/c0.js');
const F=require('../static/fork.js'),Detector=require('../static/detect.js');
const data=require('../data/history.json');
const w=new C0.World(data.L,data.seed,true).run(data.H);
assert.equal(w.birth,40955);assert.equal(w.death,40813);assert.equal(w.logs.length,84201);
assert.equal(crypto.createHash('sha256').update(Buffer.from(new BigUint64Array(w.logs.flat().map(BigInt)).buffer)).digest('hex'),data.digest);
assert.deepEqual(w.balance(),{mass:[6107,6122,6273,6074],E:30585,N:2575});
const expected=[[1,1,1,1],[6,3,6,4],[2,1,1,0]];
for(const z of data.cases){
 const {w:world,other}=F.prepare(z);
 const cuts=[null,z.h[2].i,z.h[0].i,other];
 for(const [k,i] of cuts.entries()){
  const got=F.run(z,world,i);
  assert.equal(got.events.filter(e=>e.match).length,expected[z.index][k]);
  if(!k){
    const event=got.events.find(e=>e.id===z.h[3].id&&e.k==='birth');
    assert.equal(event.parent,z.h[2].id);assert.equal(event.t,z.h[3].born);
    for(const q of got.final)assert.deepEqual(q,z.frames.at(-1).field.find(a=>a.i===q.i))
  }
  if(z.index===0&&k===1)assert.equal(got.events.find(e=>e.match).parent,25816)
 }
}
const small=new C0.World(8,241224,true),obs=new Detector(small.book);
small.sinks=e=>obs.tap(e);small.run(64*4096);small.balance();assert.equal(obs.returns.length,41);
assert.equal(obs.swaps.length,0);assert.equal(obs.chains.length,0);
const test=new C0.World(8,229);
for(const [i,id] of test.id.entries())if(id)test.disassemble(i,true);
test.run(64*100);assert.equal(test.balance().N,0);
console.log('PASS. Full lineage, 12 branch checks, material and energy balance, small world & loss of all producers.');
