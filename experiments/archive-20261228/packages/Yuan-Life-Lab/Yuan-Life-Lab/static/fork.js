'use strict';
// A fork always starts after the young A was made, before the loss of old A.
// The same random tape is used because draws never depend on the current grid.
const Branch=(()=>{
 function prepare(z){
  const w=new C0.World(64,261600);
  if(z.snap){
   const bytes=Uint8Array.from(atob(z.snap.bytes),c=>c.charCodeAt(0));
   const data=new DataView(bytes.buffer);
   for(let i=0;i<4096;i++){
    let k=i*16;w.id[i]=data.getUint16(k,true);w.rule[i]=data.getUint32(k+2,true);
    w.g[i]=bytes[k+6]-1;w.e[i]=bytes[k+7];
    for(let j=0;j<4;j++){w.f[i*4+j]=bytes[k+8+j];w.v[i*4+j]=bytes[k+12+j]}
   }
   Object.assign(w,z.snap.attr)
  }else w.run(z.h[2].born+1);
  w.balance();
  const outer=z.h[2].i,ns=Array.from(w.ns.slice(outer*4,outer*4+4));
  const other=ns.find(i=>w.id[i]&&!z.h.some(a=>a.id===w.id[i]));
  return {w,other}
 }
 function run(z,start,cut){
  let w=start.clone();
  const [a,b,c,u]=z.h;
  const x=c.i%64,y=c.i>>6,events=[],end=z.end+1;
  const region=i=>Math.abs((i%64)-x)<=2&&Math.abs((i>>6)-y)<=2;
  const basis=w.square(x,y,2);
  w.sinks=e=>{
   if(!region(e.i))return;
   if(e.k==='birth'){
    e.match=e.g===b.g&&C0.role(e.r)===C0.role(b.r);
    e.source=w.rule[e.from];e.parentSite=e.from
   }
   events.push(e)
  };
  if(cut!==null&&!w.disassemble(cut,true))throw Error('该部件不存在');
  w.run(end-w.t);
  const checks=w.balance();
  return {cut:cut===null?null:start.site(cut),events,checks,initial:basis,final:w.square(x,y,2)}
 }
 return {prepare,run}
})();
if(typeof module==='object')module.exports=Branch;
