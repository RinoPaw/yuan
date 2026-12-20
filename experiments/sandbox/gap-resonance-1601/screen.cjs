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
 const key='yuan/LEO-20261220-1601/A/dev/'+j, g=rng(key+'/tape'),init=perm(range().map(i=>+(i<K)),rng(key+'/init')),blocks0=blocks(init,8),x=init.slice(),rg=rng(key+'/credit'),e0=range().map(()=>rg()&1?1:-1),e=e0.slice(),net=zero();
 const P=perm(range(),rng(key+'/shuffleL')),Q=perm(range(),rng(key+'/shuffleR'));
 const gap=(h,d)=>{let l=0;while(!x[ix(h+d*l)]&&l<N)l++;ck(l<N,'missing anchor');return l;};
 let illegal=0,reject=0,single=0,joint=0,resonant=0;const late=[];
 for(let t=0;t<L;t++){
  const i=g()&63,kind=g()&1,u=g()/4294967296,a=g()&63,b=g()&63;
  const z=ix(i+1),c=ix(i+2),v=ix(i+3);if(x[i]===x[z]||(kind&&(x[c]!==x[z]||x[v]!==x[i]))){illegal++;continue;}
  const edges=kind?[i,c]:[i],ds=edges.map(h=>2*x[h]-1);let w=1;
  if(m==='E')w=+edges.every((h,k)=>e[h]===ds[k]);
  if(['R','RS','RA'].includes(m)){
   let l=ix(i-1),r=ix(i+(kind?4:2));
   if(m==='RS'){l=P[l];r=Q[r];}else if(m==='RA'){l=a;r=b;}
   const eq=gap(l,-1)===gap(r,1);resonant+= +eq;w=eq?1:1/8;
  }
  if(m==='G'||m==='S'){const y=x.slice();flip(y,edges);w=m==='G'?Math.min(1,4**(contacts(y)-contacts(x))):Math.min(1,2**(E4(x)-E4(y)));}
  ck(w>=0&&w<=1,'probability');if(u>=w){reject++;continue;}
  const pre=x.slice();flip(x,edges);const back=x.slice();flip(back,edges);
  ck(back.every((k,h)=>k===pre[h]),'inverse');for(let k=0;k<edges.length;k++){const h=edges[k];net[h]+=ds[k];if(m==='E')e[h]=-e[h];}
  ck(sum(x)===K&&x.every((k,h)=>(k===0||k===1)&&k-init[h]===net[ix(h-1)]-net[h]),'mass/divergence');
  if(m==='E')ck(e.every((v,h)=>(e0[h]-v)/2===net[h]),'credit');
  if(kind)joint++;else single++;if(t>=L/2)late.push([i,2*kind+ +(ds[0]>0)]);
 }
 ck(illegal+reject+single+joint===L,'proposal census');
 const D=sum(blocks(x,8).map((v,k)=>(v-blocks0[k])**2))/N;
 return {m,illegal,reject,single,joint,resonant,D,...measure(late)};
}
const peers=['Z','E','G','S','RS','RA','flow'];
for(let stage=0;stage<2;stage++){
 const rows=[];for(let j=stage*16;j<(stage+1)*16;j++){
  const arms=Object.fromEntries(['R',...peers.filter(k=>k!=='flow')].map(m=>[m,arm(m,j)]));rows.push(arms);console.log(JSON.stringify({kind:'pair',j,arms}));
 }
 const gates={};for(const k of peers){
  const ds=rows.map(a=>a.R.ok&&(k==='flow'||a[k].ok)?a.R.excess-(k==='flow'?0:a[k].excess):null);
  const ok=ds.every(n=>n!==null),mean=ok?sum(ds)/16:null,positive=ds.filter(n=>n!==null&&n>0).length;gates[k]={ok,mean,positive,pass:ok&&mean>=.025&&positive>=13};
 }
 const pass=Object.values(gates).every(v=>v.pass);console.log(JSON.stringify({kind:'gates',stage,gates,verdict:pass?(stage?'RETAIN_DEVELOPMENT_ONLY':'CONFIRM'):'ELIMINATE'}));if(!pass)break;
}
console.log(JSON.stringify({kind:'final',accounting:'PASS',formal:false}));
