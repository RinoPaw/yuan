'use strict';
// PLANTED INSTRUMENT CALIBRATION ONLY. Node run.cjs > RESULTS.json
// Verbatim archived functions: 1551/M:19-30 and 1551/OI:12-23; E final damage statement 1541/run.cjs.
// Associated streams and arrays are recreated for each dose and arm (no retries).
const K=24,N=64,left=k=>(k+23)%24,right=k=>(k+1)%24,ix=i=>i&63;
const close=(a,b)=>Math.min(ix(a-b),ix(b-a))<=3;
const seq=(n,f)=>Array.from({length:n},(_,i)=>f(i)),zero=()=>Array(N).fill(0),sum=a=>a.reduce((s,x)=>s+x,0),av=a=>sum(a)/a.length,ck=(x,m)=>{if(!x)throw Error(m)};
const rng=key=>{let h=2166136261;for(const c of key)h=Math.imul(h^c.charCodeAt(0),16777619)>>>0;return ()=>{h=(h+0x6d2b79f5)>>>0;let t=Math.imul(h^(h>>>15),1|h);t^=t+Math.imul(t^(t>>>7),61|t);return ((t^(t>>>14))>>>0)/4294967296}};
function perm(a,r){for(let i=a.length-1;i>0;i--){let j=Math.floor((i+1)*r());[a[i],a[j]]=[a[j],a[i]]}return a}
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
const arms=['plant','shuffle','random'],doses=[0,.25,.5,.75,1];
function recovery(n,key,p,m){
 const G=tag=>rng(key+'/O'+n+'/'+tag),g=G('init'),a=seq(8,b=>b*n/8),mask=n-1,un=seq(n,i=>i).filter(i=>!a.includes(i)&&!a.includes(i-1));
 const init=Array(n).fill(0);for(const i of a){let v=+(g()<.5);init[i]=v;init[i+1]=1-v}
 for(const i of perm(un.slice(),g).slice(0,3*n/8-8))init[i]=1;
 const s={x:init.slice()},probe=[];const T=16*n,H=T/2,sh=G('shift'),off=Math.floor(sh()*n/2)*2,tar=m==='plant'?a.slice():m==='shuffle'?a.map(i=>(i+off)&mask):perm(seq(n/2,i=>2*i),G('rand')).slice(0,8);
 const gp=G('enable'),en=a.map(()=>gp()<p),clock=G('background');let repaired=0;
 for(let t=0;t<T;t++){
  if(t<H){const i=Math.floor(clock()*n),j=(i+1)&mask;if(un.includes(i)&&un.includes(j))[s.x[i],s.x[j]]=[s.x[j],s.x[i]];continue}
  if(t===H){for(let b=0;b<8;b++){let i=b*n/8;while(s.x[i]===s.x[(i+1)&mask])i=(i+1)&mask;let j=(i+1)&mask,z={x:s.x.slice()};[z.x[i],z.x[j]]=[z.x[j],z.x[i]];probe.push(z);ck(i===a[b],'pulse location')}}
  // One opportunity per registered comparator; targets and activation chosen blind to perturbations.
  const b=t-H;if(b>=8||!en[b])continue;
  const i=tar[b],j=(i+1)&mask,target=s.x[i];for(let z of [s,...probe])if(z.x[i]!==target&&z.x[j]===target)[z.x[i],z.x[j]]=[z.x[j],z.x[i]];
  repaired++;
 }
 const damage=probe.map(z=>sum(s.x.map((u,i)=>+(u!==z.x[i])))/2);
 for(const z of [s,...probe])ck(sum(z.x)===3*n/8,'mass');
 return {s:1-av(damage),rawO:av(damage),targets:repaired};
}
function reunion(key,p,m){
 const G=t=>rng(key+'/M/'+t),base=G('base'),c=G('choice'),flag=G('flag'),fair=G('fair'),r=G('random'),shift=Math.floor(64*base());
 const pos=seq(24,i=>(10*Math.floor(i/4)+[0,3,4,7][i%4]+shift)&63),initial=pos.slice();
 const gap=()=>pos.map((v,i)=>(pos[(i+1)%24]-v)&63);let g=gap(),met=meter(),t=0,nested=0;
 const sc=perm(seq(128,i=>+(i<64)),G('shuffle'));
 for(let j=0;j<128;j++){
  const tile=Math.floor(6*c()),mir=c()<.5,on=flag()<p,bg=fair()<.5,other=r()<.5;
  const nest=m==='plant'?(on||bg):m==='shuffle'?sc[j]:other;nested+=+nest;
  const A=[[1,2],[1,1],[1,2]], closeA=[[1,3]], B=[[2,5],[2,6],[2,5],[2,4]];
  const walk=nest?[...A,...B,...closeA]:[...A,...closeA,...B];
  for(const [who,cell] of walk){let i=tile*4+(mir?3-who:who),to=(10*tile+(mir?7-cell:cell)+shift)&63;
    ck(!pos.includes(to)&&[1,63].includes((to-pos[i])&63),'unit hop');pos[i]=to;let d=gap();ck(sum(d)===64&&d.every(x=>x>0),'gap conservation');met.update(++t,g,d);g=d;}
  ck(pos.every((x,i)=>x===initial[i]),'cycle closure');
 }
 const {hits,eligible}=met.read();ck(t===1024&&eligible>0,'registration');return {s:hits/eligible,hits,eligible,nested};
}
function recurrence(key,p,m){
 const G=t=>rng(key+'/OI/'+t),addr=G('addr'),flag=G('flag'),blocks=G('block'),phase=G('phase');
 const offset=Math.floor(64*phase()),a=seq(16,j=>{let bit=+(phase()<.5);return j%2?[bit,1-bit,1-bit,bit]:[bit,1-bit,0,0]});
 let late=[],focus=-1;
 for(let t=0;t<8192;t++){if(!(t%64))focus=Math.floor(16*blocks());const z=Math.floor(16*addr()),j=flag()<p?focus:z,v=a[j],kind=j%2,i=(4*j+offset)&63;
   const dir=v[0]?1:-1;ck(v[0]!==v[1]&&(!kind||(v[0]===v[3]&&v[1]===v[2])),'step legality');
   [v[0],v[1]]=[v[1],v[0]];if(kind)[v[2],v[3]]=[v[3],v[2]];
   if(t>=4096)late.push([i,2*kind+ +(dir>0)]);
 }
 ck(sum(a.map(v=>sum(v)))===24,'mass'); const count=late.length;
 if(m==='shuffle'){const sh=G('shuffle'),by=seq(4,c=>perm(late.filter(v=>v[1]===c).map(v=>v[0]),sh));late=late.map(([_,c])=>[by[c].pop(),c]);}
 else if(m==='random')perm(late,G('random'));
 const v=measure(late);ck(v.ok&&count===4096,'coverage');return {s:v.excess,hits:v.hits,trials:v.trials,expected:v.expectedHits};
}
const run=()=>{const all={};for(const assay of ['recovery64','recovery256','reunion','recurrence']){
 const trials=[];for(let j=0;j<16;j++){const key='yuan/LEO-20261220-1601/B/dev/'+String(j).padStart(2,'0');const row=doses.map(p=>Object.fromEntries(arms.map(m=>[m,assay.startsWith('recovery')?recovery(Number(assay.slice(8)),key,p,m):assay==='reunion'?reunion(key,p,m):recurrence(key,p,m)])));trials.push(row);}
 const curve=Object.fromEntries(arms.map(m=>[m,doses.map((_,d)=>av(trials.map(t=>t[d][m].s)))])),v=curve.plant,monotone=v.every((x,i)=>!i||x>v[i-1]);
 const mid=Object.fromEntries(arms.slice(1).map(m=>{const d=trials.map(t=>t[2].plant.s-t[2][m].s);return [m,{difference:av(d),positive:d.filter(x=>x>0).length}]}));
 const boundary=assay.startsWith('recovery')?.15:.02;const ok=monotone&&Object.values(mid).every(g=>g.difference>=boundary&&g.positive>=13);
 all[assay]={curve,mid,monotone,ok,trials};
}return all};
console.log(JSON.stringify(run(),null,2));
