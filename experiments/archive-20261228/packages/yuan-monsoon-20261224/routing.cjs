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
// A read-only snapshot cache. Only the independent base learner gets fitted.
// The selector takes no time, map, phase, reward or unchosen ore quality.
function saveModel(b){
 if(Array.isArray(b.m))return {m:[],p:b.p.slice()};
 return {m:{g:b.m.g.slice(),w:b.m.w.slice()}};
}
function loss(b,samples){
 let sum=0;
 for(const {x,z,y} of samples){
  const v=Array.isArray(b.m)?M.mlp(b.p,x,z).a:M.value(b.m,M.fields(x,z));
  sum+=(v-y)**2;
 }
 return sum/samples.length;
}
class Router{
 constructor(crew,slow){
  this.crew=crew;this.slow=slow;this.saved=[];this.chunk=[];this.last=[];this.use=null;
  this.cacheSteps=this.cacheWrites=0;
 }
 plan(e){
  const a=this.crew;
  if(!this.use)return a.plan(e);
  this.cacheSteps++;
  return Crew.prototype.plan.call({b:this.use,n:a.n,k:a.k},e);
 }
 commit(e,plan){
   const a=this.crew,pre=this.chunk.length===11?saveModel(a.b):null;
   // No extra training. Only a successful extraction supplies the next label.
   a.commit(e,plan);
   if(!a.last.ok)return;
   const {x,z}=e.sites[plan.j];
   const s={x,z,y:a.last.y};
   this.chunk.push(s);this.last.push(s);
   if(this.last.length>4)this.last.shift();
   if(this.chunk.length===12){
     const l=loss(pre,this.chunk);
     if(l<.045&&this.saved.every(b=>loss(b,this.chunk)>1.25*l+.002)){
       this.saved.push(pre);if(this.saved.length>4)this.saved.shift();
       this.cacheWrites++;
     }
     this.chunk=[];
   }else if(this.slow)return;
   this.use=null;
   let best=loss(a.b,this.last)-.002;
   for(const b of this.saved){
      const z=loss(b,this.last);
      if(z<best){best=z;this.use=b}
   }
 }
}
const bases=['nomem','fixed11off','batch13','batch29'];
const methods=['yuan','now29',...bases,...bases.map(k=>'fast_'+k),...bases.map(k=>'slow_'+k)];
const output=[];
for(let map=261480;map<261736;map++){
 const d=newMap(map),events=Array.from({length:480},(_,i)=>encounter(d,i+1));
 const rows={};
 for(const method of methods){
   const [prefix,key]=method.split('_');
   const a=driver(key||prefix,map),ctrl=key?new Router(a,prefix==='slow'):a;
   let early=0,late=0;
   let kept=0,peak=0,active=0,slots=0;
   const length=m=>Array.isArray(m.m)?m.p.length:m.m.w.length;
   for(const e of events){
      const bank=key?ctrl.saved:(a.b.bank||[]);
      const all=length(a.b)+bank.reduce((s,b)=>s+length(b),0);
      kept+=all;peak=Math.max(all,peak);active+=length(ctrl.use||a.b);slots+=bank.length;
      const p=ctrl.plan(e);
      ctrl.commit(e,p);
      if(e.t>192){if((e.t-193)%24<12)early+=a.last.net;else late+=a.last.net}
   }
   assert(Math.abs(early+late-a.back)<1e-7);
   rows[method]={map,init:map%8,method,total:a.total,back:a.back,early,late,n:a.count,activeMean:active/480,storedMean:kept/480,storedPeak:peak,slotsMean:slots/480,cacheSteps:ctrl.cacheSteps??'',cacheWrites:ctrl.cacheWrites??''};
   output.push(rows[method]);
 }
 if(map===261480||map===261735){
  for(const [key,mode,width] of [['yuan','batch',3],['nomem','batch',7],['yuan','now',7]]){
   const g=new M.Run({map,mode,width,prune:true,memory:key!=='nomem'},D).at(480);
   for(const k of ['total','back']){
    assert.equal(g.yy[k],rows[key][k]);assert.equal(g.nn[k],rows[mode==='now'?'now29':width===3?'batch13':'batch29'][k]);
   }
  }
 }
 if(map%64===0)console.log(map);
}
const cols=Object.keys(output[0]);
fs.writeFileSync(__dirname+'/routing.csv',[cols.join(','),...output.map(x=>cols.map(k=>x[k]).join(','))].join('\n')+'\n');
console.log('routing cases',output.length)
