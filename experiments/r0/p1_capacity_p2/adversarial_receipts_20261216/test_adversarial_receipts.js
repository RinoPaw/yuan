"use strict";
// New exact synthetic adversarial fixtures. No engine, tooling I/O, clocks or RNG.
const check=(x,m)=>{if(!x)throw Error(m);};
const cp=x=>structuredCloneLike(x);
const structuredCloneLike=x=>JSON.parse(JSON.stringify(x));
const fields=["plan","batch","attempt","stream","first","last","rows"];
const expected={plan:"P",batch:"B-new",attempt:"root-0/0",stream:"S",first:20,last:24,rows:5};
const physical={...expected,origin:"independent-physical",accepted:2,actualLast:24,post:"s2+b1+u1",head:"physical-bytes"};
const footer={...expected,grade:"durable-completion",post:"s2+b1+u1",accepted:2,
  physicalHead:"physical-bytes",receiptHead:"receipt-bytes",loss:0};
const logged={origin:"receipt",head:"receipt-bytes",accepted:2};
function close(p,r,f){
  if(!p||p.origin!=="independent-physical"||!f)return "HOLD_ANCHOR";
  if(fields.some(k=>[p[k],f[k]].some(v=>v!==expected[k])))return "HOLD_EPOCH";
  if(f.grade!=="durable-completion"||f.loss!==0||f.receiptHead!==r.head||f.physicalHead!==p.head)return "HOLD_BINDING";
  if(p.actualLast!==expected.last||p.post!==f.post||p.accepted!==f.accepted||p.accepted!==r.accepted)return "HOLD_COMMIT";
  return "SYNTHETIC_ATTESTED_COMMIT";
}
check(close(physical,logged,footer)==="SYNTHETIC_ATTESTED_COMMIT","valid close");
check(close(null,logged,footer)==="HOLD_ANCHOR","comparison recorded before final state commit");
check(close({...physical,post:"s1",accepted:1},logged,footer)==="HOLD_COMMIT","last comparison not committed");
check(close({...physical,batch:"B-old"},logged,footer)==="HOLD_EPOCH","old valid footer/physical anchor");
check(close(physical,logged,{...footer,attempt:"root-0/1"})==="HOLD_EPOCH","cross attempt splice");
check(close({...physical,origin:"receipt-echo"},logged,footer)==="HOLD_ANCHOR","common-mode echo");
check(close(physical,logged,{...footer,receiptHead:"sample-tail"})==="HOLD_BINDING","footer not bound to captured bytes");

function guards(rows){
  const seen=new Map();
  for(const r of rows){
    const id=JSON.stringify([r.rules,r.exogenous,r.nativeKey,r.readDomain]);
    if(seen.has(id)&&seen.get(id)!==r.guard)return "CONFLICT_DETERMINISTIC_GUARD";
    seen.set(id,r.guard);
    if(r.compareExecuted!==r.guard)return "CONFLICT_COMPARISON_ORDER";
  }
  return "SYNTHETIC_CONSISTENT_GUARD";
}
check(close({...physical,actualLast:23},logged,footer)==="HOLD_COMMIT","last no-op missing though state and accepted count match");
const known={rules:"R",exogenous:"bath-clock",nativeKey:"target-dir0",readDomain:"all-relevant-bytes"};
const a={...known,guard:false,compareExecuted:false}, b={...known,guard:true,compareExecuted:true};
check(guards([a,b])==="CONFLICT_DETERMINISTIC_GUARD","prior two rows cannot both be raw deterministic evidence");
check(guards([a,{...b,nativeKey:"target-dir1"}])==="SYNTHETIC_CONSISTENT_GUARD","same target class need not be same key");
check(guards([a,{...b,readDomain:"another verified read set"}])==="SYNTHETIC_CONSISTENT_GUARD","genuine pre-state change");
check(guards([{...a,compareExecuted:true}])==="CONFLICT_COMPARISON_ORDER","false guard but comparison claimed");

function carrying(path){
  let active=null,born=null,epoch=0;
  for(const v of path){
    if(v.op==="enter"){
      if(active!==null)return "HOLD_OCCUPANCY";
      active=++epoch;
    } else if(v.op==="birth"){
      if(active===null)return "HOLD_BIRTH";
      born=[active,v.ticket];
    } else if(v.op==="exit"){
      if(active===null)return "HOLD_EXIT";
      active=null;born=null;
    } else if(v.op==="use"){
      if(!born||active!==born[0]||v.originBirth!==born[1])return "HOLD_REPLACED_INSTANCE";
      return "SYNTHETIC_SAME_INSTANCE";
    }
  }
  return "UNKNOWN";
}
const path=[{op:"enter"},{op:"birth",ticket:23},{op:"use",originBirth:23}];
check(carrying(path)==="SYNTHETIC_SAME_INSTANCE","stable use");
check(carrying([...path.slice(0,2),{op:"exit"},{op:"enter"},path[2]])==="HOLD_REPLACED_INSTANCE","ABA identity alias");
check(carrying([...path.slice(0,2),{op:"exit"},{op:"enter"},{op:"birth",ticket:27},path[2]])==="HOLD_REPLACED_INSTANCE","recycled opaque token");

const roster=Array.from({length:8},(_,i)=>"m"+i);
const early=roster.slice(0,4).map((root,i)=>({root,attempt:0,status:"terminal",control:+(i<2),probe:+(i<2)}));
const missing=roster.slice(4).map(root=>({root,attempt:0,status:"interrupted",control:null,probe:null}));
function bound(rows){
  if(rows.length!==roster.length||!roster.every(k=>rows.filter(r=>r.root===k&&r.attempt===0).length===1))
    return "HOLD_ROOT_SET";
  let lo=0,hi=0;
  for(const r of rows){
    if(r.status==="terminal" && [r.control,r.probe].some(v=>v!==0&&v!==1))return "HOLD_TERMINAL_OUTCOME";
    lo+=(r.probe??0)-(r.control??1);
    hi+=(r.probe??1)-(r.control??0);
  }
  return [lo/roster.length,hi/roster.length];
}
check(bound(early)==="HOLD_ROOT_SET","silent omission before first ticket");
check(bound([...early,...missing.slice(0,3),{...missing[3],attempt:1}])==="HOLD_ROOT_SET","success-only retry substitution");
check(JSON.stringify(bound([...early,...missing]))==="[-0.5,0.5]","complete cases equal, cohort effect sign not identified");
for(const [control,probe] of [[1,0],[0,1]]){
  const fills=missing.map(r=>({...r,status:"terminal",control,probe}));
  const d=probe===1?.5:-.5;
  check(JSON.stringify(bound([...early,...fills]))===JSON.stringify([d,d]),"each endpoint is attainable");
}
// A reversible native key can add or remove the same edge.
function useEffect(actual,expectedPort){
  if(!actual.independent||typeof actual.occupiedBefore!=="boolean"||typeof actual.occupiedAfter!=="boolean")return "UNKNOWN";
  return actual.port===expectedPort&&!actual.occupiedBefore&&actual.occupiedAfter?"ADDED_PORT_BOND":"NO_QUALIFYING_ADD";
}
const sameKey={key:"bond-pair",port:2,accepted:true,observerLabel:"use",independent:true};
check(useEffect({...sameKey,occupiedBefore:false,occupiedAfter:true},2)==="ADDED_PORT_BOND","actual forward effect");
check(useEffect({...sameKey,occupiedBefore:true,occupiedAfter:false},2)==="NO_QUALIFYING_ADD","reverse effect despite same key and label");
check(useEffect({...sameKey,occupiedAfter:true},2)==="UNKNOWN","missing physical effect anchor");
console.log("3 direction and effect assertions passed");
console.log("8 close/anchor, 4 guard, 3 lineage, 5 cohort assertions passed");
