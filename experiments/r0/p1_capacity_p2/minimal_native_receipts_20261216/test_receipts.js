"use strict";
// Synthetic receipt validator and deletion witnesses. No file, engine, time or RNG.
const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const ok=(b,m)=>{if(!b)throw Error(m);};
const cp=x=>JSON.parse(JSON.stringify(x));
const planned={
  build:"binary+lib+float", rules:"movement-v1", map:"target/material-v1",
  frame:"source-frame-digest", unit:"mother-0", first:20, last:24,
  clock:"phase-0", initial:"root-phys-anchor", final:"end-phys-anchor",
  loss:0, authenticated:true, postUse:"new-act-1"
};
// K=16 synthetic comparator lattice, not the engine's U53.
const tape=[
 {t:20,key:"slot7",pre:"p0",sampleWords:1,guard:"noop",cut:null,u:null,accepted:false},
 {t:21,key:"target",pre:"p0",sampleWords:4,guard:"illegal",cut:null,u:null,accepted:false},
 {t:22,key:"target",pre:"p0",sampleWords:4,guard:"tested",cut:6,u:9,accepted:false},
 {t:23,key:"target",pre:"p0",sampleWords:4,guard:"tested",cut:6,u:5,accepted:true,
   write:"birth",carrier:"C1",material:"F9",segment:"new-act-1"},
 {t:24,key:"use",pre:"p1",sampleWords:4,guard:"tested",cut:16,u:11,accepted:true,
   write:"use",carrier:"C1",segment:"new-act-1"}
];
function audit(h,r,checkPre){
  if(!h.authenticated||h.loss!==0||!["build","rules","map","frame","unit","clock","initial","final"].every(k=>h[k])) return "HOLD_WINDOW_OR_BINDING";
  if(r.length!==h.last-h.first+1||r.some((x,i)=>x.t!==h.first+i)) return "HOLD_SEQUENCE";
  let born=null, use=false;
  for(const x of r){
    if(!x.key||!x.pre||!checkPre(x.t,x.pre)||!Number.isInteger(x.sampleWords)||x.sampleWords<=0) return "HOLD_PRESTATE_OR_PROPOSAL";
    if(!["noop","illegal","tested"].includes(x.guard))return "HOLD_GUARD";
    if(x.guard==="tested"){
      if(!Number.isInteger(x.cut)||x.cut<0||x.cut>16||!Number.isInteger(x.u)||x.u<0||x.u>=16||
          typeof x.accepted!=="boolean"||x.accepted!==(x.u<x.cut))return "HOLD_ACCEPTANCE";
    } else if(x.u!==null||x.cut!==null||x.accepted!==false) return "HOLD_WORD_ACCOUNT";
    if(x.write==="birth"){
      if(!x.accepted||x.key!=="target"||!x.carrier||!x.material||!x.segment||born)return "HOLD_SOURCE";
      born=x;
    }
    if(x.write==="use"){
      if(!x.accepted||x.key!=="use"||!born||x.t<=born.t||x.segment!==born.segment||
         x.carrier!==born.carrier||x.segment!==h.postUse)return "HOLD_USE";
      use=true;
    }
  }
  return use?"PASS_SYNTHETIC_RECEIPT":born?"BIRTH_WITHOUT_USE":"NO_BIRTH";
}
const trusted=new Map([[20,"p0"],[21,"p0"],[22,"p0"],[23,"p0"],[24,"p1"]]);
const checkPre=(t,p)=>trusted.get(t)===p;
ok(audit(planned,tape,checkPre)==="PASS_SYNTHETIC_RECEIPT","full receipt");
for(const [label,why,edit] of [
 ["drop a declined proposal","HOLD_SEQUENCE",(h,t)=>t.splice(1,1)],
 ["incomplete writer","HOLD_WINDOW_OR_BINDING",(h,t)=>{h.loss=1;}],
 ["unbound comparator build","HOLD_WINDOW_OR_BINDING",(h,t)=>{delete h.build;}],
 ["stale pre-state locator","HOLD_PRESTATE_OR_PROPOSAL",(h,t)=>{t[2].pre="old";}],
 ["erase guard classification","HOLD_GUARD",(h,t)=>{delete t[1].guard;}],
 ["erase actual cut","HOLD_ACCEPTANCE",(h,t)=>{delete t[2].cut;}],
 ["add an impossible extra draw","HOLD_WORD_ACCOUNT",(h,t)=>{t[1].u=0;}],
 ["erase material source","HOLD_SOURCE",(h,t)=>{delete t[3].material;}],
 ["reuse same carrier with different activation","HOLD_USE",(h,t)=>{t[4].segment="old-act";}]
]){
  const h=cp(planned),t=cp(tape);edit(h,t);
  ok(audit(h,t,checkPre)===why,label);
}
function erased(w,group){return Object.fromEntries(Object.entries(w).filter(([k])=>k!==group));}
function witness(group,common,a,b){
  const A={...common,[group]:a},B={...common,[group]:b};
  ok(!same(A,B)&&same(erased(A,group),erased(B,group)),"expected collapse: "+group);
  console.log("collapse without",group);
}
witness("offerRecord",{accepted:[],initial:"S",final:"S"},"no-op-slot","target-refused");
witness("nativeRuleEvidence",{key:"target",accepted:false},[false,null,null],[true,4,9]);
witness("exactAcceptanceEvidence",{key:"target",guard:"legal",accepted:false,u:9},0,4);
witness("coverageAnchor",{stored:[20,22]},"complete-sparse-accepted-only","missing-target-proposal");
witness("resolvedPrestate",{clock:0,key:"target",accepted:false},["high",4],["low",0]);
witness("sourceLineage",{carrier:"C1",birthSite:3,useSite:3,use:true},["F9","new-act-1"],["already-stocked","old-act"]);
witness("nativeOrder",{keys:["birth","use"],carrier:"C1"},["birth","use"],["use","birth"]);
witness("frozenWindow",{actual:[["birth",23],["use",24]]},23,24);
witness("sampleConsumption",{sameAcceptedKeys:true,sameAcceptWords:true},["draw","retry","draw"],["draw","draw"]);
function verdict(completions,decide){
  if(completions.length===0)return "CONFLICT";
  const a=new Set(completions.map(decide));
  return a.size===1?[...a][0]:"UNRESOLVED";
}
ok(verdict([],x=>x)==="CONFLICT","no empty-set proof");
ok(verdict(["NO_TARGET","NUMERICAL_REJECT"],x=>x)==="UNRESOLVED","accepted-only projection");
ok(verdict(["NUMERICAL_REJECT","NUMERICAL_REJECT"],x=>x)==="NUMERICAL_REJECT","direct comparison receipt");
ok(verdict([{t:21,v:"NO_SPLIT"},{t:21,v:"EXIT_SPLIT"}],x=>x.v)==="UNRESOLVED","single later receipt is not first proof");
// Both actual decoders fit the retained bytes/accepts, but differ on the rejected key.
const raw=[[2,3],[0,1]];
const decA=r=>r%2===0?"K":"L", decB=r=>r<2?"K":"L";
const log=dec=>raw.map(([r,u],i)=>({t:i+1,k:dec(r),accepted:u<2}));
const accepted=dec=>log(dec).filter(row=>row.accepted);
ok(same(accepted(decA),accepted(decB))&&log(decA)[0].k!==log(decB)[0].k&&
   [0,1,2,3].filter(r=>decA(r)==="K").length===[0,1,2,3].filter(r=>decB(r)==="K").length,
   "raw equality plus accepted projection do not identify actual decoder");
console.log("5 partial-evidence verdict tests passed");
console.log("10 receipt validation cases and 9 grouped deletion witnesses passed");
