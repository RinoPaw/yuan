const {createCanvas}=require('@napi-rs/canvas'),vm=require('node:vm'),fs=require('node:fs'),assert=require('node:assert/strict');
const dom=new Map(),events={},buttons={};
function node(id=''){
 if(id&&dom.has(id))return dom.get(id);
 const n=id==='ocean'?createCanvas(600,342):{};
 Object.assign(n,{innerHTML:'',textContent:'',classList:{toggle(){}},style:{},setAttribute(){},showModal(){this.open=true},close(){this.open=false},dataset:{}});
 if(id)dom.set(id,n);return n;
}
const document={getElementById:node,querySelector:node,createElement:()=>createCanvas(600,342),addEventListener:(k,f)=>events[k]=f};
let now=0,cb;
const ctx=vm.createContext({console,document,performance:{now:()=>now},requestAnimationFrame:f=>cb=f});
const html=fs.readFileSync('tide/Yuan-Tide.html','utf8');
const run=source=>vm.runInContext(source,ctx);
for(const m of html.matchAll(/<script>([\s\S]+?)<\/script>/g))run(m[1]);
const advance=ms=>{while(ms>0){const dt=Math.min(250,ms);cb(now+=dt);ms-=dt}};
node('go').onclick();advance(9999);assert.equal(run('game.i'),2);advance(1);assert.equal(run('game.i'),3);
node('jump').onclick();assert.equal(run('game.i'),36);assert(!run('playing'));
run('speed=20;play(true)');advance(6000);assert.equal(run('game.i'),72);console.log(node('dlgTitle').textContent,run('game.agents[0].sum'));
assert.equal(run('game.agents[0].sum'),465);
run('operations.again(); start(1,2,true)');for(let i=0;i<72;i++){
 assert(run('need()'));run('selectIsland(game.next.plans[0].j)');node('one').onclick()
}
assert.equal(run('game.agents[10].sum'),465);assert.equal(run('game.agents[0].sum'),465);
run('start(2001,2,false); while(!finish()){commit(game);deal(game)}');assert(run('game.agents.every((a,i)=>a.sum===benchData[2][0][i][0])'));
for(let f of ['guide()','historyView()','ranking()','detail()','trial(2)','trial(3)','probe()','settings()']){run(f);assert(!node('body').innerHTML.includes('NaN'));console.log(f,node('body').innerHTML.length)}
console.log('PASS')
