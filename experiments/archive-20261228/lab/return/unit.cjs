const vm=require('vm'),a=require('assert/strict'),fs=require('fs'),{createCanvas}=require('@napi-rs/canvas')
const dom={},events={},content=fs.readFileSync('Mine.html','utf8')
function el(id){
 if(dom[id])return dom[id]
 return dom[id]=Object.assign(id=='cave'?createCanvas(448,248):{},{
 firstChild:{},dataset:{},classList:{toggle(){}},style:{setProperty(){}},replaceChildren(){},appendChild(){},setAttribute(){},addEventListener(k,f){events[id+'_'+k]=f},remove(){},innerHTML:'',textContent:'',showModal(){this.open=true},close(){this.open=false}})
}
let tick,time=0
const document={body:el('body'),getElementById:id=>id==="go"&&!dom.controls?.innerHTML.includes('id="go"')?null:el(id),querySelectorAll:()=>[],createElement:n=>n=='canvas'?createCanvas(448,248):el('tmp'),addEventListener(k,v){events[k]=v}};
let o=vm.createContext({console,requestAnimationFrame:f=>tick=f,atob,performance:{now:()=>time},document,matchMedia:()=>({matches:false}),setTimeout:f=>f()});
const run=s=>vm.runInContext(s,o);
for(let [,s]of content.matchAll(/<script>([\s\S]*?)<\/script>/g))run(s)
function after(n){while(n>0){let h=Math.min(n,200);tick(time+=h);n-=h}}
function click(id,data={}){events.click({target:{closest:()=>({id,dataset:data})}});for(let [key,t]of Object.entries(dom)){a.ok(!/NaN|undefined|Infinity/.test(t.innerHTML),key+' '+t.innerHTML.slice(-190))}}
tick(0)
for(let k of ['help','report','settings','notes','log','maps']){click(k);a.ok(el('dialog').open);click('close')}
for(let k of ['nn','yy']){click(null,{panel:k});click('close')}
click(null,{j:'3'});click('close')
click('go');after(9999);a.equal(run('at'),19);after(1);a.equal(run('at'),20);click('go')
for(let n of [27,125,142,154,170,254,281,308,320]){click('jump');a.equal(run('at'),n);click(null,{ev:n});a.ok(el('dialog').open);click('close');click(null,{panel:'yy'});click('close')}
click('prev');a.equal(run('at'),308);events.seek_input({target:{value:'27'}});a.equal(run('at'),27)
click('restart');click(null,{command:'proceed'});a.equal(run('at'),0)
click('go');click(null,{speed:'10'});after(24000);a.equal(run('at'),480);a.ok(el('dialog').open);click('close')
click('compete');a.equal(run('manual'),true);
for(let t=0;t<480;t++){click(null,{j:String(t%4)});if(t%20===19){a.ok(el('dialog').open);click('close')}}
click('humanLog');click('close');click('restart');click(null,{j:'2'});click('finishDay');a.equal(run('at'),20);click('close');click('watch');click(null,{command:'proceed'})
a.equal(run('manual'),false);el('mOn').checked=false;el('pOn').checked=false;el('mapChoice').value='rand';el('width').value=3;el('learning').value='now';click('settings');click(null,{command:'apply'});a.equal(run('settings.width'),3)
click('go');after(24000);a.equal(run('at'),480)
console.log('Full simulation, events, challenge, rewind, dialogs, settings and autoplay OK')

