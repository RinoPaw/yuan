'use strict';
const fs=require('fs'),assert=require('node:assert/strict'),crypto=require('node:crypto');
const C0=require('./static/c0.js');
const rows=[[22412,25540,25801,33181],[23746,24900,27053,29765],[27542,28018,29145,35550]];
const seed=261600,L=64,H=2048*4096,ref=new C0.World(L,seed,true).run(H);
const digest=crypto.createHash('sha256').update(Buffer.from(new BigUint64Array(ref.logs.flat().map(BigInt)).buffer)).digest('hex');
assert.equal(digest,'e6cd571230648423c591e6b474325426007b1e4a1ea3c5690e009e4bcdd811f8');
ref.balance();
const cases=rows.map((ids,index)=>{
 const [a,b,c,d]=ids.map(id=>ref.book[id]);
 assert(b.parent===a.id&&c.parent===b.id&&d.parent===c.id&&a.dead>c.born&&a.dead<d.born);
 assert(C0.role(a.r)===C0.role(c.r)&&C0.role(b.r)===C0.role(d.r)&&b.g===d.g);
 const end=Math.min(d.dead,H-1), h=[a,b,c,d],cx=c.i%64,cy=c.i>>6;
 const times=[b.born,c.born,a.dead,d.born,end];
 const links=ref.book.filter(x=>x.parent===d.id&&x.born<=end);
 assert(!links.some(x=>C0.role(x.r)===C0.role(a.r)));
 const parents=Object.fromEntries(h.flatMap(q=>[q.parent,q.mate]).filter(Boolean).map(id=>[id,ref.book[id]]));
 return {index,ids,h,cx,cy,end,times,links,parents,frames:[]}
});
const w=new C0.World(L,seed);
for(const [t,z] of cases.flatMap(z=>z.times.map(t=>[t,z])).sort((a,b)=>a[0]-b[0])){
 w.run(t-w.t+1);w.balance();
 if(t===z.h[2].born){
  const buf=Buffer.alloc(4096*16),attr={};
  for(let k of ['lo','hi','t','last','birth','death','feed','heat','act','count'])attr[k]=w[k];
  for(let i=0;i<4096;i++){
   const k=i*16;buf.writeUInt16LE(w.id[i],k);buf.writeUInt32LE(w.rule[i],k+2);
   buf[k+6]=w.g[i]+1;buf[k+7]=w.e[i];
   for(let j=0;j<4;j++){
    assert(w.f[4*i+j]<256&&w.v[4*i+j]<256);
    buf[k+8+j]=w.f[4*i+j];buf[k+12+j]=w.v[4*i+j];
   }
  }
  z.snap={attr,bytes:buf.toString('base64')};
 }
 const field=w.square(z.cx,z.cy,3);
 const meta={};
 for(const q of field)if(q.id)meta[q.id]=ref.book[q.id];
 z.frames.push({t,field,meta,count:w.count});
}
const out=JSON.stringify({seed,L,H,digest,records:ref.logs.length,births:ref.birth,deaths:ref.death,cases});
fs.writeFileSync('data/history.json',out+'\n');
console.log('lineage',digest,'length',out.length);
