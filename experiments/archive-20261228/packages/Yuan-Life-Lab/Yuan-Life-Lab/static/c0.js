'use strict';
// Yuan C0, combination branch (mode 2), drive 4. All draws in this branch
// have power-of-two bounds. Keep both state words, return the low product.
const C0=(()=>{
const read=(r,i)=>(r>>>(3*i))&7;
function table(f){let v=0;for(let i=0;i<8;i++)v|=f(i)<<(3*i);return v}
const base=[i=>i^1,i=>i^(i&1?2:0),i=>i^((i&3)===3?4:0),i=>(i&4)|((i&1)<<1)|((i&2)>>1),i=>(i&1)|((i&2)<<1)|((i&4)>>1)].map(table);
const combine=(a,b)=>table(i=>read(a,read(b,i)));
const pair=(r,c)=>((read(r,c?1:3)&3)<<2)+(read(r,c?2:4)&3);
function role(r){const p=pair(r,1),q=pair(r,0);return 256*(r&3)+16*Math.min(p,q)+Math.max(p,q)}
class World{
 constructor(L,seed,trace=false){
  if(![8,16,32,64].includes(L)||!Number.isInteger(seed)||seed<1||seed>99999999)throw Error('初始编号不在范围内');
  const n=L*L;Object.assign(this,{L,n,seed,lo:4059001+seed,hi:0,t:0,last:0,birth:0,death:0,feed:0,heat:0,act:0,removed:0,count:0});
  for(let k of ['g','e','rule','id'])this[k]=new Int32Array(n);
  this.g.fill(-1);this.e.fill(2);
  this.f=new Int32Array(4*n);this.v=new Int32Array(4*n);
  this.ns=new Int32Array(4*n);
  this.trace=trace;this.book=[];this.logs=[];this.sinks=null;
  for(let i=0;i<n;i++){
   const y=i-i%L;
   this.ns.set([(i+L)%n,(i-L+n)%n,y+((i+1)%L),y+((i+L-1)%L)],i*4);
   for(let k=0;k<4;k++)this.f[4*i+(this.next()&3)]++;
   const a=this.next()&3,b=this.next()&3;
   if(this.next100()<60){
    const g=a*4+b;this.g[i]=g;this.rule[i]=base[g%5];this.id[i]=++this.last;this.count++;
    if(trace){const q={id:this.last,i,g,r:this.rule[i],born:-1,dead:null,parent:0,mate:0};this.book[q.id]=q;this.logs.push([0,0,q.id,i,0,0,g,q.r])}
   }else{this.f[4*i+a]++;this.f[4*i+b]++}
  }
  this.mass=this.balance().mass;
 }
 shift(){
  let h=this.hi,l=this.lo;
  l^=(l>>>12)|(h<<20);h^=h>>>12;
  h^=(h<<25)|(l>>>7);l^=l<<25;
  l^=(l>>>27)|(h<<5);h^=h>>>27;
  this.hi=h;this.lo=l;
 }
 next(){this.shift();return Math.imul(this.lo,1332534557)}
 next100(){
  this.shift();
  const u=(BigInt(this.hi>>>0)<<32n)+BigInt(this.lo>>>0);
  return Number(BigInt.asUintN(64,u*2685821657736338717n)%100n)
 }
 clone(){
  const w=Object.assign(Object.create(World.prototype),this);
  for(let k of ['g','e','id','rule','f','v'])w[k]=this[k].slice();
  w.trace=false;w.book=[];w.logs=[];w.sinks=null;return w;
 }
 disassemble(i,byHand=false){
  const g=this.g[i],id=this.id[i],r=this.rule[i];
  if(g<0||!id)return false;
  this.f[i*4+(g>>2)]++;this.f[i*4+(g&3)]++;
  this.g[i]=-1;this.id[i]=0;this.rule[i]=0;this.count--;
  if(byHand)this.removed++;else this.death++;
  if(this.trace){this.book[id].dead=this.t;this.logs.push([this.t,2,id,i,0,0,g,r])}
  if(this.sinks)this.sinks({k:byHand?'remove':'death',id,t:this.t,i,r,g});
  return true
 }
 run(n){
  const {f,v,g,e,rule,id,ns}=this,mask=this.n-1;
  for(let tEnd=this.t+n;this.t<tEnd;this.t++){
   const i=this.next()&mask,d=this.next()&3,j=ns[4*i+d],a=this.next()&3,ev=this.next()&63,choice=this.next()&1,drive=this.next()&7,dec=this.next()&127,rel=this.next()&63;
   this.next();this.next();
   const ik=4*i+a,jk=4*j+a;
   if(drive<4&&e[i]<4){e[i]++;this.feed++}
   if(!rel&&e[i]){e[i]--;this.heat++}
   if(rel===1&&v[ik]){v[ik]--;f[ik]++;this.heat++}
   if(!dec&&g[i]>=0)this.disassemble(i);
   if(ev<16){if(f[ik]){f[ik]--;f[jk]++}continue}
   if(ev<24){if(v[ik]){v[ik]--;v[jk]++}continue}
   if(g[i]<0)continue;
   const r=rule[i];
   if(ev<40){
    const k=j*4+(r&3);
    if(f[k]&&e[j]){f[k]--;v[k]++;e[j]--;this.act++}
    continue
   }
   if(g[j]>=0)continue;
   const z=pair(r,choice),a1=4*j+(z>>2),b1=4*j+(z&3);
   if(!v[a1]||!f[b1])continue;
   v[a1]--;f[b1]--;
   const p=ns[i*4+(d^1)],m=id[p];
   const nr=!m?r:choice?combine(r,rule[p]):combine(rule[p],r);
   const q=++this.last;
   id[j]=q;rule[j]=nr;g[j]=z;this.birth++;this.heat++;this.count++;
   if(this.trace){
    this.book[q]={id:q,i:j,g:z,r:nr,parent:id[i],mate:m,born:this.t,dead:null};
    this.logs.push([this.t,1,q,j,id[i],m,z,nr])
   }
   if(this.sinks)this.sinks({k:'birth',id:q,t:this.t,i:j,g:z,r:nr,parent:id[i],mate:m,from:i,other:m?p:-1});
  }
  return this
 }
 site(i){
  return {i,x:i%this.L,y:Math.floor(i/this.L),id:this.id[i],r:this.rule[i],g:this.g[i],e:this.e[i],f:Array.from(this.f.slice(4*i,4*i+4)),v:Array.from(this.v.slice(4*i,4*i+4))}
 }
 square(cx,cy,R){
  const sites=[],L=this.L;
  for(let y=-R;y<=R;y++)for(let x=-R;x<=R;x++)sites.push(this.site(((cy+y+L)%L)*L+(cx+x+L)%L));
  return sites
 }
 balance(){
  const mass=[0,0,0,0];let E=0,N=0;
  for(let i=0;i<this.n;i++){
   const g=this.g[i];E+=this.e[i];
   if(this.e[i]<0||this.e[i]>4)throw Error('能量越界');
   if(g>=0){mass[g>>2]++;mass[g&3]++;N++}
   for(let j=i*4;j<i*4+4;j++){
    if(this.f[j]<0||this.v[j]<0)throw Error('材料越界');
    mass[j%4]+=this.f[j]+this.v[j];E+=this.v[j]
   }
  }
  if(this.mass&&(String(this.mass)!==String(mass)||E+this.heat!==this.n*2+this.feed||N!==this.count))throw Error('守恒检查未通过');
  return {mass,E,N}
 }
}
return {World,read,combine,base,role,pair}
})();
if(typeof module==='object')module.exports=C0;
