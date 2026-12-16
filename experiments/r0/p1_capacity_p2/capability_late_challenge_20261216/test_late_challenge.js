"use strict";
// Exact equal-cost abstract preparation/challenge control, not native dynamics.
const check=(x,m)=>{if(!x)throw Error(m);};
const tasks=[0,1];
const candidates={
  "left specialism": {commit:[1,0],source:"fixed"},
  "right specialism": {commit:[0,1],source:"fixed"},
  "generated support": {commit:[1,1],source:"generated"},
  "preloaded broad tool": {commit:[1,1],source:"fixed"}
};
function cycle(strategy,first,second){
  const preparation={paid:1, tick:1, ordinaryFeed:2};
  const path=[first,second].map((task,i)=>({task,attempt:i+1,workpiece:i+1,
    production:strategy.commit[task], use:strategy.commit[task]}));
  return {preparation,path};
}
const both=name=>tasks.flatMap(i=>tasks.map(j=>cycle(candidates[name],i,j)));
const early=name=>both(name).reduce((z,a)=>z+a.path[0].use,0);
const twice=name=>both(name).reduce((z,a)=>z+(a.path.every(y=>y.use)?1:0),0);
check(early("left specialism")===2&&early("right specialism")===2,"blind fixed specialization = 1/2");
check(twice("left specialism")===1&&twice("right specialism")===1,"two independent later challenges = 1/4 for specialism");
check(early("generated support")===4&&twice("generated support")===4,"broad generated fixture");
check(JSON.stringify(both("generated support"))===JSON.stringify(both("preloaded broad tool")),"preloaded broad tool defeats score despite replacement workpieces");
check(tasks.every(i=>cycle(candidates[i===0?"left specialism":"right specialism"],i,0).path[0].use),"challenge leakage gives specialist perfect first challenge");
check(Object.values(candidates).every(z=>cycle(z,0,1).preparation.paid===1),"all branches started equally");
console.log("equal-cost blind menu: first 1/2, both 1/4; true broad/preloaded broad scores identical; key leakage defeats control");
