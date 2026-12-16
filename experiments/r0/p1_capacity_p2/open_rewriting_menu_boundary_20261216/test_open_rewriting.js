"use strict";
// Exact finite abstract machine, not the Yuan engine.
const eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const check=(ok,m)=>{if(!ok)throw Error(m);};
const initial={payload:0,writer:0,selector:0,stage:0,owner:"origin-0"};
function step(machine, s, a){
  const next={...s,stage:s.stage+1};
  let y=null,receipt=null;
  if(a==="stamp0"||a==="stamp2"){
    const mask=Number(a.slice(-1));
    // A legal operation makes a new physical operator bearer; the interpreter remains fixed.
    next.writer=mask; next.owner="writer-born-"+next.stage;
    receipt={effect:"write-operator",before:s.writer,after:mask,owner:next.owner};
  } else if(a==="write0"||a==="write1"){
    const u=Number(a.slice(-1));
    const consumed=machine==="endogenous"?s.writer:([0,2][s.selector]);
    const idx=(consumed>>u)&1;
    if(idx)next.payload=s.payload^(1<<u);
    receipt={effect:"attempt-payload",u,from:s.payload,to:next.payload,
      owner:machine==="endogenous"?s.owner:"fixed-menu"};
  } else if(a==="read0"||a==="read1"){
    y=(s.payload>>Number(a.slice(-1)))&1;
    receipt={effect:"physical-read",usedPayload:s.payload};
  } else if(a==="select1"){
    next.selector=1; receipt={effect:"selection"};
  } else throw Error(a);
  return {state:next,y,receipt};
}
function run(machine, tape){
  let now=initial;
  return tape.map(a=>{const r=step(machine,now,a);now=r.state;return r;});
}
const base=["stamp0","read1","write0","write1","read1"];
const alt=["stamp2","read1","write0","write1","read1"];
const badControl=["stamp2","select1","write1","read1"];
const x=run("endogenous",base), z=run("endogenous",alt), n=run("menu",alt);
check(x[1].y===z[1].y&&z[1].y===n[1].y,"identical immediate output");
check(x[2].state.payload===z[2].state.payload&&z[2].state.payload===n[2].state.payload,"non-discriminating write input");
check(x[3].state.payload===0&&n[3].state.payload===0&&z[3].state.payload===2,"first changed later write");
check(z[3].receipt.owner===z[0].receipt.owner&&z[4].receipt.usedPayload===z[3].receipt.to&&z[4].y===1,"same writer and actual downstream use");
check(n[4].y===0&&run("menu",badControl).at(-1).y===1,"allowing selection defeats the comparison");

// Any finite declared experiment tree can be cloned as a finite prewired policy.
// This reproduces the projected record, not an independently checked physical read/write source.
const acts=["stamp0","stamp2","write0","write1","read0","read1","select1"];
const proj=r=>[r.state.payload,r.state.writer,r.state.selector,r.y,
  r.receipt.effect,r.receipt.before??null,r.receipt.after??null,r.receipt.from??null,r.receipt.to??null];
let edges=0;
function compile(s, remaining){
  if(remaining===0)return {};
  return Object.fromEntries(acts.map(a=>{
    const r=step("endogenous",s,a);
    edges++;
    return [a,[proj(r),compile(r.state,remaining-1)]];
  }));
}
const depth=5;
const trie=compile(initial,depth);
let verified=0;
function verify(s,tree,d){
  if(d===0)return;
  for(const a of acts){
    const r=step("endogenous",s,a),picked=tree[a];
    check(eq(picked[0],proj(r)),"finite-menu clone");
    verified++; verify(r.state,picked[1],d-1);
  }
}
verify(initial,trie,depth);
check(edges===19607&&verified===19607,"full finite intervention tree");
// The finite policy need not match any later test: all measured paths still agree.
let q=trie;
for(const a of alt.slice(0,depth))q=q[a][1];
check(!Object.hasOwn(q,"write1"),"outside frozen horizon, no claim");
// A uniform read/store rule modifies its own later operand memory; no new opcode.
function apply(state,{arg,dst},ticket){
 const before={...state};
 const k="w"+arg;
 const v=before[k];
 const after={...state,[dst]:v};
 return {before,after,receipt:{ticket,read:k,write:dst,v}};
}
const m={w0:0,w1:1,shadow:1,out:0};
const own=apply(m,{arg:0,dst:"w1"},1), sham=apply(m,{arg:0,dst:"shadow"},1);
check(own.after.out===sham.after.out,"current output equal in uniform self-store");
for(const arg of [0,1]){
 const a=apply(own.after,{arg,dst:"out"},2), b=apply(sham.after,{arg,dst:"out"},2);
 check(a.after.out===0&&b.after.out===arg,"same opcode reads changed operand");
}
const rollback=apply(own.after,{arg:0,dst:"shadow"},2);
check(apply(rollback.after,{arg:1,dst:"out"},3).after.out===0,"sham change cannot recover");
check(apply({...own.after,w1:1},{arg:1,dst:"out"},3).after.out===1,"isolated operand restoration recovers"); // explicit synthetic intervention

// A menu more permissive than two constants: all affine GF(2) functions.
// The fourth corner is necessary and sufficient against this fixed family.
const points=[[0,0],[0,1],[1,0],[1,1]], target=points.map(([x,y])=>x&y);
const affine=Array.from({length:8},(_,i)=>points.map(([x,y])=>(i&1)^(((i>>1)&1)&x)^(((i>>2)&1)&y)));
check(!affine.some(f=>eq(f,target)),"AND outside closed affine family");
for(let omit=0;omit<4;omit++)check(affine.some(f=>f.every((z,i)=>i===omit||z===target[i])),"any three corners fit");
check(affine.every(f=>f.reduce((x,y)=>x^y,0)===0)&&target.reduce((x,y)=>x^y,0)===1,"parity certificate");
check(eq(target.map(z=>affine[z][0]),target),"input-dependent selection of constants defeats exclusion");
console.log("uniform self-store and all affine four-corner checks passed");
console.log("same readout; first divergent write and downstream use; fixed menu sham; 19607 finite-tree edges verified");
