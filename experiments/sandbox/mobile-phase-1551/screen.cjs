'use strict';
// LEO-1551 line A. Pure abstract exclusion-ring sandbox (no external imports).
const N=64,K=24,T=1024,CAP=131072,arms=['E','Z','G','R','F','P','M'];
const mod=i=>i&63,left=k=>(k+23)%24,right=k=>(k+1)%24;
const sum=a=>a.reduce((s,v)=>s+v,0),ck=(v,m)=>{if(!v)throw Error(m);};
const seq=(n,f)=>Array.from({length:n},(_,i)=>f(i));
function rng(key){let h=2166136261;for(const c of key)h=Math.imul(h^c.charCodeAt(0),16777619)>>>0;
 return ()=>{h=(h+0x6d2b79f5)>>>0;let t=Math.imul(h^(h>>>15),1|h);t^=t+Math.imul(t^(t>>>7),61|t);return(t^(t>>>14))>>>0;};}
function perm(a,g){for(let i=a.length-1;i>0;i--){let v;const n=i+1,lim=4294967296-4294967296%n;do{v=g();}while(v>=lim);
const j=v%n;[a[i],a[j]]=[a[j],a[i]];}return a;}
const ckEq=(a,b)=>a.length===b.length&&a.every((v,i)=>v===b[i]);
function batchKey(j){
 const key='yuan/LEO-20261220-1551/A/dev/'+j,pos=perm(seq(N,i=>i),rng(key+'/init')).slice(0,K).sort((a,b)=>a-b);
 const gen=n=>rng(key+'/'+n),bits=(n,g)=>seq(n,()=>g()&1);
 return {pos,key,ph:bits(K,gen('phase')),site:bits(N,gen('fixed')),sign:bits(N,gen('sign')).map(v=>2*v-1)};
}
const cells=pos=>{const x=Array(N).fill(-1);pos.forEach((s,i)=>x[s]=i);return x;};
const gaps=p=>p.map((s,k)=>mod(p[right(k)]-s));
function meter(){
 const pending=Array(K).fill(null);let eligible=0,hits=0;
 return {update(t,g,d){
  const gain=d.map((v,k)=>g[k]!==1&&v===1);
  for(let k=0;k<K;k++){
   let e=pending[k];
   if(e&&(t>e.t+96||gain[k])){hits+=+(t<=e.t+96&&gain[k]&&e.l&&e.r);pending[k]=null;}
   else if(e){e.l=e.l||gain[left(k)];e.r=e.r||gain[right(k)];}
   if(t>=129&&t<=928&&g[k]===1&&d[k]===2){pending[k]={t,l:false,r:false};eligible++;}
  }
 },read(){return {eligible,hits};}};
}
function arm(m,I,types){
 const gen=rng(I.key+'/proposal'),rg=rng(I.key+'/annealed'),pg=rng(I.key+'/perm'),pos=I.pos.slice(),
 x=cells(pos),x0=x.map(k=>+(k>=0)),ph=I.ph.slice(),e=I.sign.slice(),flux=Array(N).fill(0),ks=[],met=meter();
 let g=gaps(pos),n=0,illegal=0,yoked=0,denied=0,V=0,nV=0;
 while(ks.length<T&&n<CAP){
  const i=gen()&63,kind=gen()&1,u=gen()/4294967296; n++;
  const b=mod(i+1),c=mod(i+2),z=mod(i+3);
  const occupied=j=>+(x[j]>=0);
  if(occupied(i)===occupied(b)||(kind&&(occupied(c)!==occupied(b)||occupied(z)!==occupied(i)))){illegal++;continue;}
  if(types&&kind!==types[ks.length]){yoked++;continue;}
  const edges=kind?[i,c]:[i],dir=edges.map(t=>occupied(t)?1:-1);
  const ids=edges.map((t,l)=>x[dir[l]===1?t:mod(t+1)]);
  const next=pos.slice();ids.forEach((k,j)=>next[k]=mod(pos[k]+dir[j]));const d=gaps(next);
  let w=1;
  if(m==='E')w=+edges.every((t,j)=>e[t]===dir[j]);
  if(m==='G')w=Math.min(1,4**(d.filter(v=>v===1).length-g.filter(v=>v===1).length));
  if(['R','F','P','M'].includes(m)){
   const values=m==='R'?seq(K,()=>rg()&1):m==='F'?pos.map(p=>I.site[p]):ph;
   w=ids.some(k=>(g[left(k)]===1&&values[left(k)]===values[k])||(g[k]===1&&values[k]===values[right(k)]))?1:1/8;
  }
  if(u>=w){denied++;continue;}
  if(m==='P'||m==='M'){
   for(let k=0;k<K;k++)if(g[k]===1&&d[k]!==1){ph[k]^=1;ph[right(k)]^=1;}
   if(m==='P'){const before=sum(ph);perm(ph,pg);ck(sum(ph)===before,'phase shuffle totals');}
  }
  const old=x.slice();
  for(let j=0;j<edges.length;j++){const t=edges[j],v=mod(t+1);[x[t],x[v]]=[x[v],x[t]];
   flux[t]+=dir[j];if(m==='E')e[t]=-e[t];}
  const rev=x.slice();for(const t of edges){const v=mod(t+1);[rev[t],rev[v]]=[rev[v],rev[t]];}
  ck(ckEq(rev,old),'reverse');
  for(let k=0;k<K;k++)pos[k]=next[k];
  ck(ckEq(cells(pos),x)&&new Set(pos).size===K&&sum(d)===N&&d.every(v=>v>0),'mass/IDs/order/exclusion');
  ck(x.every((v,j)=>+(v>=0)-x0[j]===flux[mod(j-1)]-flux[j]),'local flux');
  if(m==='E')ck(e.every((v,j)=>(I.sign[j]-v)/2===flux[j]),'credit ledger');
  ks.push(kind);met.update(ks.length,g,d);g=d;
  if(ks.length>T/2&&ks.length%32===0){
   V+=sum(x.map((_,i)=>{let n=0;for(let a=0;a<8;a++)n+=+(x[mod(i+a)]>=0);return (n-3)**2;}))/N;nV++;
  }
 }
 ck(n===illegal+yoked+denied+ks.length,'proposal ledger');
 if(types)ck(ckEq(ks,types.slice(0,ks.length)),'ordered type yoke');
 const {eligible,hits}=met.read(),joint=sum(ks);ck(eligible>=hits,'meter');
 return {types:ks,data:{n,illegal,yoked,denied,single:ks.length-joint,joint,eligible,hits,R:eligible?hits/eligible:null,
  lateV:nV?V/nV:null,complete:ks.length===T}};
}
function run(){
 const control=arms.filter(m=>m!=='M'),batches=[];
 for(let stage=0;stage<2;stage++){
  const rows=[];
  for(let j=16*stage;j<16*(stage+1);j++){
   const I=batchKey(j), lead=arm('E',I,null),out={E:lead.data};
   for(const m of arms.filter(m=>m!=='E'))out[m]=arm(m,I,lead.types).data;
   rows.push(out);console.log(JSON.stringify({j,arms:out}));
  }
  const deltas={};
  for(const m of control){
   const ok=rows.every(a=>a.M.complete&&a[m].complete&&a.M.R!==null&&a[m].R!==null);
   if(!ok){deltas[m]={pass:false,reason:'denominator or cap'};continue;}
   const dif=rows.map(a=>a.M.R-a[m].R),mean=sum(dif)/16,wins=dif.filter(v=>v>0).length;
   deltas[m]={mean,wins,pass:mean>=.020&&wins>=13};
  }
  const pass=control.every(m=>deltas[m].pass);batches.push({stage,deltas,pass});
  console.log(JSON.stringify({stage,deltas,pass}));if(!pass)break;
 }
 console.log(JSON.stringify({verdict:batches.length===2&&batches.every(b=>b.pass)?'NOMINATE_SLOW_TRACK':'ELIMINATE',pairs:batches.length*16,formal:0}));
}
run();
