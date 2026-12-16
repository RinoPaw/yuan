"use strict";
// Pure exhaustive digital countermodels; Boolean variables are abstract switches.
// No program I/O, model runner, random stream, experiment or native assumptions.
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const must=(b,m)=>{if(!b)throw Error(m);};
const base={a:1,b:1,record:0,cue:0,map:0,interpretationOn:1,ordinaryFeed:1,service:1};

function one(model, c, tick=0){
 const {a,b,record,cue,map,interpretationOn,ordinaryFeed,service}=c;
 let A,B,route,source;
 if(model==="coupled"||model==="split"||model==="servo"){
  const needed=model==="split"?1:interpretationOn;
  const availability=model==="servo"?service:1;
  A=+(b&&ordinaryFeed&&needed&&availability);
  B=+(a&&ordinaryFeed&&availability);
  route=interpretationOn&&availability?(record^map):null;
  source=model==="servo"?"external actuator":"local";
 }else{
  A=B=ordinaryFeed;
  route=interpretationOn?(cue^map):null;
  source="fixed template under uniform feed";
 }
 // Both obligations are newly instantiated if completed; no surviving old ID counts.
 const tokens=[A?"A:new:"+tick:null,B?"B:new:"+tick:null];
 return {A,B,route,tokens,source};
}
const project=o=>[o.A,o.B,o.route,o.tokens];
const names=["coupled","template","servo","split"];
for(const rc of [0,1]){
 for(let tick=0;tick<4;tick++){
  const s={...base,record:rc,cue:rc};
  must(names.every(m=>eq(project(one(m,s,tick)),project(one("coupled",s,tick)))),"baseline alias and token turnover");
 }
}
const state=(k,v)=>({...base,[k]:v});
const vary=(k,v)=>names.map(m=>project(one(m,state(k,v))).slice(0,3));
must(eq(vary("b",0),[[0,1,0],[1,1,0],[0,1,0],[0,1,0]]),"direct B→next A vs vacancy refill");
must(eq(vary("record",1),[[1,1,1],[1,1,0],[1,1,1],[1,1,1]]),"trace/direct cue in first physical route");
must(eq(vary("service",0),[[1,1,0],[1,1,0],[0,0,null],[1,1,0]]),"same ordinary feed, remove directed actuator");
must(eq(vary("interpretationOn",0),[[0,1,null],[1,1,null],[0,1,null],[1,1,null]]),"cross-link from interpretation to first new A");

for(let f=0;f<128;f++){
 const vals=Array.from({length:7},(_,i)=>(f>>i)&1);
 const c={a:vals[0],b:vals[1],record:vals[2],cue:vals[3],map:vals[4],
          interpretationOn:vals[5],ordinaryFeed:vals[6],service:1};
 must(eq(project(one("servo",c)),project(one("coupled",c))),"any allowed interior perturbation aliases hidden external controller");
}
for(const r of [0,1]){
 const c={...base,record:r,cue:r};
 must(one("coupled",{...c,map:1}).route===1-one("coupled",c).route,"reader-map test");
}
// Finite store of authorization tickets; ordinary feed is unchanged and
// every replacement is a genuinely new object, never a recovered old shell.
function permits(c, stock, tick){
 const A=+(c.ordinaryFeed&&stock[0]>0), B=+(c.ordinaryFeed&&stock[1]>0);
 return {A,B,route:c.interpretationOn?(c.record^c.map):null,
   tokens:[A?"A:new:"+tick:null,B?"B:new:"+tick:null],
   stock:[stock[0]-A,stock[1]-B],bound:"consumer-only stock"};
}
for(const H of [1,2,8,32]){
 let stock=[H,H];
 for(let t=0;t<H;t++){
  const result=permits(base,stock,t);
  must(eq(project(result),project(one("coupled",base,t))),"preloaded budget matches any selected finite window");
  stock=result.stock;
 }
 must(eq(stock,[0,0])&&permits(base,stock,H).A===0&&one("coupled",base,H).A===1,"first exhausted ticket");
}
must(permits(state("b",0),[1,1],0).A===1&&one("coupled",state("b",0)).A===0,"one matched functional dependency beats waiting for depletion");
must(permits(state("record",1),[1,1],0).route===1,"stock model has actual readout, not cue substitution");
// Sequential repair restores a damaged role before the complementary renewal.
function repair(model,target){
 let c={...base,[target]:0};
 const schedule=target==="a"?["a","b"]:["b","a"];
 const recovered=[];
 for(const k of schedule){
  const o=one(model,c,recovered.length);
  c={...c,[k]:k==="a"?o.A:o.B};
  recovered.push([c.a,c.b,o.route]);
 }
 return recovered;
}
for(const target of ["a","b"]){
 must(eq(repair("coupled",target),[[1,1,0],[1,1,0]]),"same-history local recovery");
 must(eq(repair("coupled",target),repair("servo",target)),"exterior mirror also repairs");
}
// The intervention itself is relayed by the exterior unless the cue source is decoupled.
const routeTable=[];
for(const h of [0,1])for(const x of [0,1])routeTable.push([h,x,h,x,h===x]);
must(eq(routeTable.filter(row=>row[4]).map(row=>row.slice(2,4)),[[0,0],[1,1]]),"feedback carries even a perturbed trace");
must(eq(routeTable.filter(row=>!row[4]).map(row=>row.slice(2,4)),[[0,1],[1,0]]),"independently frozen donor feed separates the two");
console.log("all exact synthetic comparisons passed: turnover, four split signatures, hidden-servo equivalence (128 inputs), reversible reader map");
