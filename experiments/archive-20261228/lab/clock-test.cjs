const {createCanvas}=require('@napi-rs/canvas'),vm=require('node:vm'),fs=require('node:fs'),assert=require('node:assert/strict');
const byID=new Map(), events={};
function el(id=''){
 if(id&&byID.has(id))return byID.get(id);
 const elem=id==='map'?createCanvas(1280,960):{};
 Object.assign(elem,{id,innerHTML:'',textContent:'',style:{setProperty(k,v){this[k]=v}},classList:{toggle(){},remove(){}},querySelector:()=>el(),dataset:{},showModal(){},close(){}});
 if(id)byID.set(id,elem);return elem;
}
const document={getElementById:el,querySelectorAll:()=>[],createElement:(s)=>s==='canvas'?createCanvas(640,480):el(),body:el(),addEventListener:(k,f)=>events[k]=f};
let cb,now=0;
const ctx=vm.createContext({document,console,performance:{now:()=>now},requestAnimationFrame:f=>cb=f,structuredClone,location:{protocol:'file:'}});
const run=script=>vm.runInContext(script,ctx);
const data=fs.readFileSync('valley/Yuan-Valley.html','utf8');
for(const a of data.matchAll(/<script>([\s\S]+?)<\/script>/g))run(a[1]);
const frame=dt=>cb(now+=dt);
function advance(ms,by=50){while(ms>=by){frame(by);ms-=by}if(ms)frame(ms)}
assert.equal(run('speed'),1);assert.ok(el('speeds').innerHTML.includes('10 秒/天'));
assert.equal(run('dayTime(599)'),'9.9');assert.equal(run('dayTime(600)'),'0.0');
el('run').onclick();advance(5000,100);assert.equal(run('w.t'),300);assert.equal(el('weather').style['--day-progress'],'50%');
el('run').onclick();advance(1100);assert.equal(run('w.t'),300);el('run').onclick();
advance(4999,100);assert.equal(run('w.t'),599);frame(1);assert.equal(run('w.t'),600);
const dayState=run('JSON.stringify([w.t,w.p,w.e,w.mind.mu,w.hist.map(x=>x.outcome)])');
console.log('1x 9999 ms 599 steps, 10000 ms 600 steps. Paused 1100 ms, zero extra steps.');
frame(51);assert.ok(el('weather').innerHTML.includes('第 2 天'));
events.visibilitychange.call(document,document.hidden=true);assert.equal(run('running'),false);document.hidden=false;
el('prev').onclick();assert.ok(run('replay()'));el('live').onclick();assert.ok(!run('replay()'));
for (const s of [5,20,100]){
 run('reset();setSpeed('+s+');play(true)');advance(10000/s);
 assert.equal(run('JSON.stringify([w.t,w.p,w.e,w.mind.mu,w.hist.map(x=>x.outcome)])'),dayState);
 console.log('Identical day at',s,'x in',10000/s,'ms');
}
run('reset();setSpeed(1)');el('takeover').onclick();run("action('meal',null,0)");advance(1400,50);assert.equal(run('running'),false);assert.equal(run('w.e'),12);assert.equal(run('w.count'),1);
console.log('Manual meal stopped, health',run('w.e'));
run('reset();setSpeed(1);play(true)');advance(5000);run('setSpeed(5)');advance(1000);assert.equal(run('w.t'),600);
run('reset(3,false,"mean",0);setSpeed(20);play(true)');advance(6000);assert.equal(run('w.t'),7200);assert.ok(el('weather').innerHTML.includes('夏'));
console.log('Mixed speeds and summer transition passed');el('help').onclick();assert.ok(el('content').innerHTML.includes('10 秒'));console.log('PASS')
