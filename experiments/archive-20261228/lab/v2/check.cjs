const vm=require('node:vm'),assert=require('node:assert/strict'),fs=require('node:fs'),{createCanvas}=require('@napi-rs/canvas');
const html=fs.readFileSync('Yuan-Tide-2.html','utf8'),els=new Map(),events={};
function n(id){
 if(els.has(id))return els.get(id);
 let e=id==='ocean'?createCanvas(600,342):{};
 let set=new Set();
 Object.assign(e,{classList:{toggle(s,b){if(b??!set.has(s))set.add(s);else set.delete(s)},contains(k){return set.has(k)}},style:{},dataset:{},addEventListener(){},setAttribute(){},textContent:'',innerHTML:'',showModal(){this.open=true},close(){this.open=false},scrollIntoView(){},isConnected:true,value:0});
 els.set(id,e);return e
}
const document={body:n('body'),getElementById:n,querySelector:n,querySelectorAll:()=>[],createElement:()=>createCanvas(600,342),addEventListener(k,f){events[k]=f}};
let now=0,update;
const env=vm.createContext({document,console,performance:{now:()=>now},requestAnimationFrame:fn=>{update=fn},setTimeout:fn=>fn()});
const run=s=>vm.runInContext(s,env),after=dt=>{while(dt>0){let step=Math.min(250,dt);update(now+=step);dt-=step}};
for(let [,source] of html.matchAll(/<script>([\s\S]*?)<\/script>/g))run(source);
const click=id=>n(id).onclick();
const trigger=b=>events.click({target:{closest:()=>({dataset:b})}});
const content=()=>{for(const [k,e] of els){if(k==='body'||k==='inside')assert(!/NaN|undefined|Infinity/.test(e.innerHTML),k+' '+e.innerHTML.slice(0,500))}};
console.log('first',n('inside').innerHTML.slice(-565),n('choices').innerHTML, n('lamps').innerHTML);
for(const id of ['guide','log','test','all','detail','schedule','probe','settings']){click(id);content();click('close')}
click('go');after(9999);assert.equal(run('game.i'),2);after(1);assert.equal(run('game.i'),3);
click('jump');assert.equal(run('game.i'),36);assert(!run('playing'));click('jump');assert.equal(run('pointer'),36);
let changes=run('feedback()');console.log('day 13',changes.before,changes.receipts[0].base,changes.after);
for(let op of ['learn','schedule','terms','detail','probe']){trigger({do:op});content();click('close')}
trigger({tab:'1'});trigger({model:changes.main.active});content();click('close');click('backLive');
trigger({tab:'0'});trigger({rate:'20'});click('go');after(6000);assert.equal(run('game.i'),72);
console.log('ending',n('dlgTitle').textContent,run('game.teams[0].sum'));
assert.equal(run('game.teams[0].sum'),526.2);click('close');
for(let i=0;i<72;i++){
 run('inspect('+i+')');const p=run('shown().main');
 for(let j=0;j<3;j++){
  const val=run('breakdown(shown().main,'+j+')');assert(Math.abs(val.bias+val.simple+val.pairs-val.row.score)<1e-6);
 }
 assert(Math.abs(p.total-p.later-p.now)<1e-6);
 assert.equal(run('feedback().frame.i'),i);
 for(let op of ['learn','schedule','terms']){trigger({do:op});content();click('close')}
 if(i===36){
  trigger({deep:'1'});content();assert(n('inside').innerHTML.includes('抽样权重'));
  let svg=n('inside').innerHTML.match(/<svg class="wires deep"[\s\S]*?<\/svg>/)[0];fs.writeFileSync('wire.svg',svg.replace('<svg ','<svg xmlns="http://www.w3.org/2000/svg" width="952" height="766" style="font-family:Noto Sans CJK SC" '));
  fs.writeFileSync('isles.png',n('ocean').toBuffer('image/png'))
 }
}
for(let l of [0,1,2]){
 run('start(1,2,'+l+',true)');for(let i=0;i<72;i++){
  const p=run('shown().main');assert(run('need()'));
  if(p.boost)trigger({switch:'1'});
  trigger({sail:String(p.j)});assert.equal(run('need()'),false);
  click('one');assert.equal(run('game.teams[0].sum'),run('game.teams.at(-1).sum'));
 }
 console.log('paired',l,run('game.teams[0].sum'));
 if(l===2)assert.equal(run('game.teams[0].sum'),465);
 click('close');
}
run('start(1,2,0,false)');trigger({rate:'5'});click('go');after(47999);assert.equal(run('game.i'),71);after(1);assert.equal(run('game.i'),72);
trigger({do:'test'});trigger({do:'rerun'});console.log(n('check').textContent);assert(n('check').textContent.endsWith('有 0 局差异。'));
console.log('all checks passed')
