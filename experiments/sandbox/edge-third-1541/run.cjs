"use strict";
// Standalone replay: node run.cjs (JSON object with every pair and the fixed decision).
function demand(v,msg){if(!v)throw Error(msg)}
function rng(key){let h=2166136261;for(const c of key)h=Math.imul(h^c.charCodeAt(0),16777619)>>>0;return n=>{let lim=4294967296-4294967296%n;for(;;){h=(h+0x6D2B79F5)>>>0;let t=Math.imul(h^(h>>>15),1|h);t^=t+Math.imul(t^(t>>>7),61|t);let u=(t^(t>>>14))>>>0;if(u<lim)return u%n}}}
const sum=a=>a.reduce((x,y)=>x+y,0),av=a=>sum(a)/a.length,eq=(a,b)=>a.length===b.length&&a.every((x,i)=>x===b[i]);
function one(N,k){
 const T=16*N,H=T/2,M=3*N/8,mask=N-1,key='yuan/LEO-20261220-1541/A/dev/'+N+'/'+k+'/';
 const ir=rng(key+'init'),tr=rng(key+'proposal'),x0=Array.from({length:N},(_,i)=>+(i<M));
 for(let i=N-1;i>0;i--){let j=ir(i+1);[x0[i],x0[j]]=[x0[j],x0[i]]}
 const c0=x0.map(()=>ir(2)?1:-1),tape=Array.from({length:T},()=>2*tr(N)+tr(2));
 const assignments={};
 for(const m of [4,N]){const r=rng(key+'pool'+m);assignments[m]=tape.map(p=>{const a=p>>1,b=(a+2)&mask,la=a-a%m,lb=b-b%m,u=la+r(m);if(!(p&1))return [u];let q=r(la===lb?m-1:m),v=lb+q;if(la===lb&&v>=u)v++;return [u,v]})}
 const zero=()=>Array(N).fill(0);
 function init(){return {x:x0.slice(),c:c0.slice(),f:zero(),v:zero(),single:0,joint:0,skip:0,history:2166136261}}
 function cp(s){return {...s,x:s.x.slice(),c:s.c.slice(),f:s.f.slice(),v:s.v.slice()}}
 function ck(s,dx,mode){demand(s.x.every(v=>v===0||v===1)&&sum(s.x)===M,'mass');
 demand(s.x.every((v,i)=>v-x0[i]-dx[i]===s.f[(i-1)&mask]-s.f[i]),'divergence');
 demand(sum(s.v)===s.single+2*s.joint,'crossings');if(mode==='E')demand(s.c.every((v,i)=>c0[i]-v===2*s.f[i]),'credit')}
 function step(s,p,t,mode){if(p<0)return false;const i=p>>1,j=(i+1)&mask,b=(i+2)&mask,d=(i+3)&mask,joint=p&1,x=s.x;
 if(x[i]===x[j]||(joint&&(x[i]!==x[d]||x[b]!==x[j]))){if(mode==='R'||mode==='F')s.skip++;return false}
 let first=i,second=b;if(mode==='S4'||mode==='G'){const as=assignments[mode==='S4'?4:N][t];first=as[0];second=as[1]}
 let dir=x[i]?1:-1,dir2=-dir,w=mode==='E'||mode==='S4'||mode==='G';
 if(w&&(s.c[first]!==dir||(joint&&s.c[second]!==dir2)))return false;
 function swap(edge,right,credit,sgn){x[edge]^=1;x[right]^=1;s.f[edge]+=sgn;s.v[edge]++;if(w)s.c[credit]=-sgn}
 swap(i,j,first,dir);if(joint)swap(b,d,second,dir2);if(joint)s.joint++;else s.single++;
 s.history=Math.imul(s.history^(p+1),16777619)>>>0;s.history=Math.imul(s.history^t,16777619)>>>0;return true}
 function D(x){let v=0;for(let i=0;i<N;i++){let change=0;for(let j=0;j<N/8;j++){let ix=(i+j)&mask;change+=x[ix]-x0[ix]}v+=change*change}return v/N}
 function run(mode,tt){const s=init(),out=Array(T).fill(-1),probe=[],delta=[];let mid;
 for(let t=0;t<T;t++){if(t===H){mid=s.x.slice();for(let b=0;b<8;b++){
 const z=cp(s),dx=zero();let i=b*N/8;while(z.x[i]===z.x[(i+1)&mask])i=(i+1)&mask;
 let j=(i+1)&mask;[z.x[i],z.x[j]]=[z.x[j],z.x[i]];dx[i]=z.x[i]-s.x[i];dx[j]=-dx[i];delta.push(dx);probe.push(z)}}
 // R consumes the original primary proposal on every ticket; only the recorded admission clock gates it.
 const primary=tape[t];if(mode==='R' && tt[t]>=0)demand(primary===tt[t],'proposal address/type');
 const op=mode==='R'?(tt[t]<0?-1:primary):tt[t];
 if(step(s,op,t,mode))out[t]=op;for(let z of probe)step(z,op,t,mode)}
 ck(s,zero(),mode);probe.forEach((z,j)=>ck(z,delta[j],mode));const damage=probe.map(z=>sum(s.x.map((u,i)=>+(u!==z.x[i])))/2);
 const o={D:D(s.x),O:av(damage),single:s.single,joint:s.joint,skips:sum(probe.map(z=>z.skip)),probeDamage:damage};
 if(mode==='R'||mode==='F')demand(s.skip===0,'healthy missed obligation');return {s,out,o,mid}}
 const e=run('E',tape),r=run('R',e.out);
 demand(eq(r.out,e.out)&&eq(r.s.x,e.s.x)&&eq(r.mid,e.mid)&&r.s.history===e.s.history,'strict replay');
 const times=[],ev=[];for(let t=0;t<T;t++)if(e.out[t]>=0){times.push(t);ev.push(e.out[t])}
 const old=ev.slice(),mix=rng(key+'shuffle');let swaps=0;
 function overlap(p,q){const i=p>>1,j=q>>1;const u=(i-j)&mask,v=(j-i)&mask;return u<(q&1?4:2)||v<(p&1?4:2)}
 for(let h=0;h<32*ev.length;h++){let u=mix(ev.length-1),v=u+1+mix(Math.min(16,ev.length-1-u));
 let p=ev[u],q=ev[v];if((p&1)!==(q&1)||overlap(p,q))continue;
 let ok=true;for(let l=u+1;l<v;l++)if(overlap(p,ev[l])||overlap(q,ev[l])){ok=false;break}
 if(ok){ev[u]=q;ev[v]=p;swaps++}}
 const ft=Array(T).fill(-1);for(let l=0;l<ev.length;l++)ft[times[l]]=ev[l];
 const f=run('F',ft);
 demand(eq(f.out,ft)&&eq(f.s.v,e.s.v)&&eq(f.s.f,e.s.f)&&eq(f.s.x,e.s.x),'F flow');
 demand(ft.every((p,t)=>(p<0)===(e.out[t]<0)&&(p<0||(p&1)===(e.out[t]&1))),'wait/type');
 return {N,k,changed:av(ev.map((v,i)=>+(v!==old[i]))),swaps,E:e.o,R:r.o,F:f.o,S4:run('S4',tape).o,G:run('G',tape).o,Z:run('Z',tape).o}
}
function stats(a){let m=av(a),se=Math.sqrt(sum(a.map(x=>(x-m)**2))/(a.length*(a.length-1)));return {m,pos:a.filter(x=>x>0).length,lo95:m-2.039513446*se,hi95:m+2.039513446*se,lo90:m-1.695518783*se,hi90:m+1.695518783*se}}
function experiment(){let rows=[],scales=[];
 for(const N of [64,256]){const rs=Array.from({length:32},(_,i)=>one(N,i));rows.push(...rs);
 const modes=['E','S4','G','R','F','Z'];let means=Object.fromEntries(modes.map(m=>[m,{D:av(rs.map(r=>r[m].D)),O:av(rs.map(r=>r[m].O)),skips:sum(rs.map(r=>r[m].skips))}]));
 let contrast=Object.fromEntries(['R','F','Z'].map(m=>[m,stats(rs.map(r=>r[m].O-r.E.O))]));
 let gradient=['D','O'].every(x=>means.E[x]<=means.S4[x]&&means.S4[x]<=means.G[x]&&means.E[x]<means.G[x]);
 let advantage=Object.values(contrast).every(c=>c.m>=.2&&c.pos>=24&&c.lo95>0),changed=av(rs.map(r=>r.changed)),equivalent=Object.fromEntries(['R','F'].map(m=>[m,contrast[m].lo90>=-.2&&contrast[m].hi90<=.2]));
 scales.push({N,changed,means,contrast,gradient,advantage,equivalent,pass:gradient&&advantage&&changed>=.25})}
 let decision=scales.every(x=>x.pass)?'RETAIN_DEV':['R','F'].some(m=>scales.every(x=>x.equivalent[m]&&(m!=='F'||x.changed>=.25)))?'REPRODUCED_DOWNGRADE':'DOWNGRADE_SMOOTHING_ONLY';
 return {scales,decision,conservation:'PASS',formalSeeds:0,rows}}
if(typeof module!=='undefined' && typeof require!=='undefined' && require.main===module)console.log(JSON.stringify(experiment()));
