'use strict';
// Observer only. The "possible handoff" here has fewer filters than the
// historical inventory audit. Never use a match to alter a world.
class Detector{
 constructor(book){this.book=book;this.returns=[];this.swaps=[];this.chains=[];this.manual=new Set();this.byEnd=new Map()}
 tap(e){
  if(e.k==='remove')this.manual.add(e.id);
  if(e.k!=='birth')return;
  const d=this.book[e.id],c=this.book[d.parent],b=c&&this.book[c.parent],a=b&&this.book[b.parent];
  const same=(x,y)=>C0.role(x.r)===C0.role(y.r);
  if(!b||!same(b,d)||same(b,c))return;
  this.returns.push([b.id,c.id,d.id]);
  if(!a||!same(a,c)||a.dead===null||a.dead<=c.born||a.dead>=d.born||b.g!==d.g||this.manual.has(a.id))return;
  const step=[a.id,b.id,c.id,d.id];
  this.swaps.push(step);this.byEnd.set(d.id,step);
  const prev=this.byEnd.get(b.id);
  if(prev)this.chains.push([...prev,c.id,d.id])
 }
 results(){return {returns:this.returns,swaps:this.swaps,two:this.chains}}
}
if(typeof module==='object')module.exports=Detector;
