'use strict';
// LEO-1541/B: self-contained deterministic, no native/model imports or filesystem access.
const N=64,K=512,CAP=65536;
const ix=i=>i&63,dist=(i,j)=>Math.min(ix(i-j),ix(j-i));
const sum=a=>a.reduce((s,v)=>s+v,0);
const eq=(a,b)=>a.length===b.length && a.every((v,i)=>v===b[i]);
const ck=(ok,msg)=>{if(!ok)throw Error(msg);};
function rng(k){let h=2166136261;for(const c of k)h=Math.imul(h^c.charCodeAt(0),16777619)>>>0;
 return ()=>{h=(h+0x6d2b79f5)>>>0;let t=Math.imul(h^(h>>>15),1|h);t^=t+Math.imul(t^(t>>>7),61|t);return(t^(t>>>14))>>>0;};}
const perm=(a,g)=>{for(let i=a.length-1;i>0;i--){const n=i+1,lim=4294967296-4294967296%n;let v;do{v=g()}while(v>=lim);const j=v%n;[a[i],a[j]]=[a[j],a[i]];}return a;};
const blocks=(x,n)=>x.map((_,i)=>{let s=0;for(let j=0;j<n;j++)s+=x[ix(i+j)];return s;});
const energy=x=>sum(blocks(x,4).map(v=>v*v));
const contacts=x=>sum(x.map((v,i)=>v*x[ix(i+1)]));
function arm(m,key,init,signs,p,types){
 const g=rng(key+'/proposal'),x=init.slice(),e=signs.slice(),f=Array(N).fill(0), anchors=[],ks=[],b0=blocks(x,8);
 let illegal=0,yoked=0,denied=0,n=0,hit=0,trials=0,V=0,Vn=0;
 while(n<CAP && ks.length<K){
  const i=g()&63,kind=g()&1,u=g()/4294967296;n++;
  const end=ix(i+(kind?3:1)),b=ix(i+1),c=ix(i+2);
  if(x[i]===x[b]||(kind&&(x[c]!==x[b]||x[end]!==x[i]))){illegal++;continue;}
  if(types && types[ks.length]!==kind){yoked++;continue;}
  const edges=kind?[i,c]:[i],dir=edges.map(t=>x[t]?1:-1);
  let w=1;
  if(m==='E')w=+(edges.every((t,j)=>e[t]===dir[j]));
  if(['W','WS','WP'].includes(m)){
   const a=ix(i-1),z=ix(end+1),v=m==='WS'?init:x;
   w=(v[m==='WP'?p[a]:a]||v[m==='WP'?p[z]:z])?1:1/8;
  }
  if(m==='T'||m==='TP'){
   const found=anchors.slice(-4).some(a=>{const d=dist(i,m==='TP'?p[a]:a);return d===1||d===2;});
   w=found?1:1/8;
  }
  const flip=y=>edges.forEach(t=>{y[t]^=1;y[ix(t+1)]^=1;});
  if(m==='S'||m==='G'){const y=x.slice();flip(y);w=m==='G'?Math.min(1,4**(contacts(y)-contacts(x))):Math.min(1,2**(energy(x)-energy(y)));}
  if(u>=w){denied++;continue;}
  const y=x.slice();flip(x);const back=x.slice();flip(back);ck(eq(y,back),'inverse');
  for(let j=0;j<edges.length;j++){const t=edges[j]; f[t]+=dir[j]; if(m==='E')e[t]=-e[t];}
  ck(sum(x)===24&&x.every((v,j)=>(v===0||v===1)&&v-init[j]===f[ix(j-1)]-f[j]),'material/local flux');
  if(m==='E')ck(e.every((v,j)=>(signs[j]-v)/2===f[j]),'credit');
  const k=ks.length;
  if(k>=128)for(let l=9;l<=16;l++){trials++;hit+=+(dist(i,anchors[k-l])<=3);}
  anchors.push(i);ks.push(kind);
  if((k+1)>K/2 && (k+1)%32===0){V+=sum(blocks(x,8).map(v=>(v-3)**2))/N;Vn++;}
 }
 ck(n===illegal+yoked+denied+ks.length,'attempt census');
 if(types)ck(eq(ks,types.slice(0,ks.length)),'ordered type yoke');
 const ok=ks.length===K; if(ok)ck(trials===3072 && Vn===8,'clock');
 const joints=sum(ks);
 return {raw:{m,ok,n,illegal,yoked,denied,single:ks.length-joints,joint:joints,crossings:ks.length+joints,hit,trials,D:sum(blocks(x,8).map((v,i)=>(v-b0[i])**2))/N,V:Vn?V/Vn:null},types:ks};
}
const cmp={W:['Z','E','G','S','WS','WP'],T:['Z','E','G','S','TP']};
let todo=['W','T'];
const verdict={};
for(let stage=0;stage<2&&todo.length;stage++){
 const rows=[];
 for(let j=stage*16;j<(stage+1)*16;j++){
  const key='yuan/LEO-20261220-1541/B/dev/'+j;
  const init=perm(Array.from({length:N},(_,i)=>+(i<24)),rng(key+'/init'));
  const dirG=rng(key+'/sign'),signs=init.map(()=>dirG()&1?1:-1);
  const p=perm(init.map((_,i)=>i),rng(key+'/perm'));
  const lead=arm('E',key,init,signs,p,null),a={E:lead.raw};
  if(lead.raw.ok)for(const m of new Set(todo.flatMap(t=>[t,...cmp[t]])))if(m!=='E')a[m]=arm(m,key,init,signs,p,lead.types).raw;
  console.log(JSON.stringify({kind:'pair',j,arms:Object.values(a)}));
  rows.push(a);
 }
 const next=[];
 for(const t of todo){
  const contrasts={};
  for(const m of cmp[t]){const ds=rows.map(r=>r[t]?.ok&&r[m]?.ok?(r[t].hit-r[m].hit)/3072:null);
   const complete=ds.every(x=>x!==null),positive=ds.filter(v=>v!==null&&v>0).length;
   const mean=complete?sum(ds)/16:null;
   contrasts[m]={mean,positive,complete,pass:complete&&mean>=.025&&positive>=13};
  }
  const pass=Object.values(contrasts).every(z=>z.pass);
  verdict[t]=pass?(stage?'RETAIN_DEV_SIGNATURE':'CONFIRM'):Object.values(contrasts).every(v=>v.complete)?'ELIMINATE':'NO_RETENTION_INCOMPLETE';
  console.log(JSON.stringify({kind:'gate',stage,t,contrasts,verdict:verdict[t]}));
  if(pass&&!stage)next.push(t);
 }
 todo=next;
}
console.log(JSON.stringify({kind:'final',verdict,conservation:'PASS',type_order_yoke:'PASS',formal_seed_access:false}));
