// Deterministic audit on the frozen six-P boundary restriction, not the sampler.
const assert=(p,why)=>{if(!p)throw Error(why)};
const bit=i=>1<<i, ends=i=>bit(i)|bit(i+1);
const can=(x,i)=>!(x&(i===0?0:bit(i-1))) && !(x&bit(i));
function bond(live,g,i){
 if((live&ends(i))!==ends(i))return [g,false];
 if(g&bit(i))return [g^bit(i),true];
 if(can(g,i)&&can(g,i+1))return [g|bit(i),true];
 return [g,false];
}
const isfree=(g,i)=>can(g,i);
const contacts=live=>[0,1,2,3,4].filter(i=>(live&ends(i))===ends(i)).length;
function remove(live,g,i,u=.125){
 if(!(live&bit(i))||!isfree(g,i))return [live,false];
 const out=live&~bit(i), dk=contacts(out)-contacts(live), de=-16*dk;
 const accept=Math.exp(-Math.max(0,(de-20)/20+dk*Math.log(2)));
 return u<accept?[out,true]:[live,false];
}
function insert(live,i,u=.125){
 assert(!(live&bit(i)),"insert");
 const out=live|bit(i),dk=contacts(out)-contacts(live),de=-16*dk;
 const accept=Math.exp(-Math.max(0,(de+20)/20+dk*Math.log(2)));
 assert(u<accept,"raw coin would not accept insertion");return out;
}
function checkMatching(live,g){
 let used=0;
 for(let i=0;i<5;i++)if(g&bit(i)){const e=ends(i);assert((live&e)===e&&!(used&e),"illegal single-port state");used|=e}
}
const edges=g=>[0,1,2,3,4].filter(i=>g&bit(i)).map(i=>''+i+(i+1)).join(',')||'-';
let common=0;
for(let i=0;i<6;i++)common=insert(common,i);
const [ancestor,ancestorOK]=bond(common,0,0);
assert(common===63&&ancestor===1&&ancestorOK,"common reachable state");
const [erased,eraseOK]=bond(common,ancestor,0);
assert(erased===0&&eraseOK,"one-key erase");
let left=ancestor,right=erased,L=common,R=common;
const proposal=[1,0,2,1,3,2,-1,-2,4,-6];
const expect=[[0,1],[1,0],[1,0],[0,1],[0,1],[1,0],[1,1],[1,1],[1,0],[0,1]];
for(let j=0;j<proposal.length;j++){
 const k=proposal[j];let a,b;
 if(k>=0){[left,a]=bond(L,left,k);[right,b]=bond(R,right,k)}
 else{[L,a]=remove(L,left,-k-1);[R,b]=remove(R,right,-k-1)}
 checkMatching(L,left);checkMatching(R,right);
 assert(+a===expect[j][0]&&+b===expect[j][1],"verdict "+j);
 if(j<9)assert(L===R,"premature material divergence");
 console.log(j+1,k>=0?"slot6:"+k+(k+1):"slot4/out:"+(-k-1),+a,+b,edges(left),edges(right),
             L.toString(2).padStart(6,'0'),R.toString(2).padStart(6,'0'));
}
assert(L===60&&R===28&&left===16&&right===8,"terminal roles");
// Minimal preparation on this declared restricted alphabet: shared keys
// 01/12/23/34 inclusive plus successful shared exits of 0 or 1 only.
// The first source of an outcome difference at 45 is held out as the probe.
const todo=[[63,1,0,[]]],seen=new Set, winners=[];
for(let j=0;j<todo.length;j++){
 const [live,a,b,w]=todo[j], sig=[live,a,b].join(':');
 if(seen.has(sig))continue;seen.add(sig);
 const goal=live===60 && bond(live,a,4)[1] && !bond(live,b,4)[1];
 if(goal)winners.push(w);
 for(let k=0;k<4;k++){
   const [u]=bond(live,a,k), [v]=bond(live,b,k);
   if(u!==a||v!==b)todo.push([live,u,v,w.concat(k)]);
 }
 for(let i of [0,1]){
   const [u]=remove(live,a,i),[v]=remove(live,b,i);
   if(u===v&&u!==live)todo.push([u,a,b,w.concat(-i-1)]);
 }
}
assert(winners.length>0&&winners[0].length<=8,"restricted search confirms schedule");
console.log("visited",seen.size,"goal_classes",winners.length,"min_prep",winners[0].length,
            "one_shortest",winners[0].join(','));
