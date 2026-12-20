'use strict';
// Pure, dependency-free Node entry point. All pseudo-random draws are from fresh named
// development streams; no file, shell, native model or network access.
const N=64,K=24,L=8192, ix=i=>i&63, sum=a=>a.reduce((s,v)=>s+v,0);
const ck=(p,s)=>{if(!p)throw Error(s);}, close=(a,b)=>Math.min(ix(a-b),ix(b-a))<=3;
function rng(key){let h=2166136261;for(const c of key)h=Math.imul(h^c.charCodeAt(0),16777619)>>>0;
 return ()=>{h=(h+0x6d2b79f5)>>>0;let t=Math.imul(h^(h>>>15),1|h);t^=t+Math.imul(t^(t>>>7),61|t);return(t^(t>>>14))>>>0;};}
function perm(a,r){for(let i=a.length-1;i>0;i--){let z,n=i+1,lim=4294967296-4294967296%n;do{z=r();}while(z>=lim);let j=z%n;[a[i],a[j]]=[a[j],a[i]];}return a;}
const range=()=>Array.from({length:N},(_,i)=>i), blocks=(x,w)=>x.map((_,i)=>{let n=0;for(let k=0;k<w;k++)n+=x[ix(i+k)];return n;});
const E4=x=>sum(blocks(x,4).map(n=>n*n)), contacts=x=>sum(x.map((v,i)=>v*x[ix(i+1)])), zero=()=>Array(N).fill(0);
const flip=(x,edges)=>{for(const i of edges){x[i]^=1;x[ix(i+1)]^=1;}};
function measure(late){
 const freq=Array.from({length:4},zero),tot=Array(4).fill(0), trial=Array.from({length:4},()=>Array(4).fill(0));
 for(const [i,c] of late){freq[c][i]++;tot[c]++;}
 let hits=0,T=0;
 for(let t=16;t<late.length;t++)for(let l=9;l<=16;l++){const [i,g]=late[t],[j,h]=late[t-l];hits+=+close(i,j);T++;trial[g][h]++;}
 let EH=0;for(let g=0;g<4;g++)for(let h=0;h<4;h++)if(trial[g][h]){
  let s=0;for(let i=0;i<N;i++)for(let d=-3;d<=3;d++)s+=freq[g][i]*(freq[h][ix(i+d)]-(g===h&&d===0?1:0));
  let den=tot[g]*(tot[h]-(g===h?1:0));ck(den>0&&s>=0&&s<=den,'shuffle combinatorics');
  EH+=trial[g][h]*s/den;
 }
 return {classes:tot,hits,trials:T,expectedHits:EH,excess:T?(hits-EH)/T:null,ok:late.length>=32};
}
function arm(m,j){
 const key='yuan/LEO-20261220-1551/B/dev/'+j, g=rng(key+'/tape');
 const init=perm(range().map(i=>+(i<K)),rng(key+'/init')),blocks0=blocks(init,8),x=init.slice(),e0=range().map((v,i,a)=>0);
 const rg=rng(key+'/credit');for(let i=0;i<N;i++)e0[i]=rg()&1?1:-1;const e=e0.slice(),net=zero();
 const mat=perm(range(),rng(key+'/fabric')),mate=zero();for(let p=0;p<N;p+=2){mate[mat[p]]=mat[p+1];mate[mat[p+1]]=mat[p];}
 const path=m==='IS'?perm(range(),rng(key+'/path')):range(),destR=zero(),destL=zero();for(let i=0;i<N;i++){destR[path[i]]=m==='IF'?path[i]:path[ix(i+1)];destL[path[i]]=m==='IF'?path[i]:path[ix(i-1)];}
 let R=zero(),B=zero(),waveIn=0,lostR=0,lostB=0;
 let illegal=0,reject=0,single=0,joint=0,rw=0;
 const isO=['O','OS','OF'].includes(m), isI=['I','IS','IF'].includes(m),late=[];
 function matchOK(){for(let i=0;i<N;i++)ck(mate[i]!==i&&mate[mate[i]]===i,'matching involution');}
 matchOK();
 for(let t=0;t<L;t++){
  const i=g()&63,kind=g()&1,u=g()/4294967296,a=g()&63,b=g()&63;
  if(isO&&m!=='OF'){const p=mate[a],q=mate[b];if(a!==b&&p!==b){
   const old=(x[a]^x[p])+(x[b]^x[q]),fresh=(x[a]^x[q])+(x[b]^x[p]);
   if(m==='OS'||fresh<=old){mate[a]=q;mate[q]=a;mate[b]=p;mate[p]=b;rw++;}
  }matchOK();}
  if(isI&&(t+1)%16===0){
   const r=zero(),z=zero();for(let k=0;k<N;k++){r[destR[k]]=Math.trunc(3*R[k]/4);z[destL[k]]=Math.trunc(3*B[k]/4);}
   lostR+=sum(R)-sum(r);lostB+=sum(B)-sum(z);R=r;B=z;
  }
  const z=ix(i+1),c=ix(i+2),v=ix(i+3);if(x[i]===x[z]||(kind&&(x[c]!==x[z]||x[v]!==x[i]))){illegal++;continue;}
  const edges=kind?[i,c]:[i],ds=edges.map(h=>2*x[h]-1);let w=1;
  if(m==='E')w=+edges.every((h,k)=>e[h]===ds[k]);
  if(isO)w=edges.every(h=>x[mate[h]]!==x[mate[ix(h+1)]])?1:1/8;
  if(isI)w=edges.every(h=>R[h]*B[h]>0)?1:1/8;
  if(m==='G'||m==='S'){const y=x.slice();flip(y,edges);w=m==='G'?Math.min(1,4**(contacts(y)-contacts(x))):Math.min(1,2**(E4(x)-E4(y)));}
  if(u>=w){reject++;continue;}
  const pre=x.slice();flip(x,edges);const back=x.slice();flip(back,edges);
  ck(back.every((k,h)=>k===pre[h]),'inverse');for(let k=0;k<edges.length;k++){const h=edges[k],d=ds[k];net[h]+=d;if(m==='E')e[h]=-e[h];if(isI){R[h]+=d;B[h]+=d;waveIn+=d;}}
  ck(sum(x)===K&&x.every((k,h)=>(k===0||k===1)&&k-init[h]===net[ix(h-1)]-net[h]),'mass/divergence');
  if(m==='E')ck(e.every((v,h)=>(e0[h]-v)/2===net[h]),'credit');
  if(isI)ck(sum(R)===waveIn-lostR&&sum(B)===waveIn-lostB,'pulse account');
  if(kind)joint++;else single++;if(t>=L/2)late.push([i,2*kind+ +(ds[0]>0)]);
 }
 ck(illegal+reject+single+joint===L,'proposal census');matchOK();
 if(isI)ck(sum(R)===waveIn-lostR&&sum(B)===waveIn-lostB,'final pulse account');
 const D=sum(blocks(x,8).map((v,k)=>(v-blocks0[k])**2))/N;
 return {m,illegal,reject,single,joint,rw,D,...measure(late)};
}
const peers={O:['Z','E','G','S','OS','OF','flow'],I:['Z','E','G','S','IS','IF','flow']};let todo=['O','I'];const verdict={};
for(let stage=0;stage<2&&todo.length;stage++){
 const rows=[];
 const modes=[...new Set(todo.flatMap(c=>[c,...peers[c].filter(x=>x!=='flow')]))];
 for(let j=stage*16;j<(stage+1)*16;j++){const arms=Object.fromEntries(modes.map(m=>[m,arm(m,j)]));rows.push(arms);console.log(JSON.stringify({kind:'pair',j,arms}));}
 const next=[];for(const x of todo){const gates={};
  for(const c of peers[x]){const ds=rows.map(a=>!a[x].ok||(c!=='flow'&&!a[c].ok)?null:a[x].excess-(c==='flow'?0:a[c].excess));
   const ok=ds.every(n=>n!==null),mean=ok?sum(ds)/16:null,positive=ds.filter(n=>n!==null&&n>0).length;
   gates[c]={ok,mean,positive,pass:ok&&mean>=.025&&positive>=13};
  }const good=Object.values(gates).every(v=>v.pass);
  verdict[x]=good?(stage?'RETAIN_DEVELOPMENT_ONLY':'CONFIRM'):'ELIMINATE';
  if(good&&!stage)next.push(x);console.log(JSON.stringify({kind:'gates',stage,candidate:x,gates,verdict:verdict[x]}));
 }todo=next;
}
console.log(JSON.stringify({kind:'final',verdict,accounting:'PASS',formal:false}));
