// Exact static partition fixture only.
function audit(){
 const out=[],fct=n=>[1,1,2,6][n],choose=(n,k)=>k<0||k>n?0:fct(n)/fct(k)/fct(n-k);
 const p=(a,n)=>BigInt(a)**BigInt(n);
 for(const N of [2,3])for(const mode of ["double","single","matched"])for(const aa of [1,2]){
  const d=mode==="matched"?37:1,F=mode==="matched"?54:2,W=F,S=mode==="matched"?10:2;
  const es=[];for(let i=0;i<N;i++)for(let j=i+1;j<N;j++)es.push([i,j]);
  const totals=()=>Array(8).fill(0n),x=totals(),y=totals();let orbits=0,states=0n;
  function local(f){
   let a=[];
   for(let s=0;s<=(mode==="double"?Math.min(1,Math.floor(f/2)):f);s++){
    let r=f-s*(mode==="double"?2:1);
    for(let nf=0;nf<=r;nf++)for(let nw=0;nw<=r-nf;nw++){
     const mult=choose(f,s*(mode==="double"?2:1))*choose(r,nf)*choose(r-nf,nw);
     const wt=BigInt(mult)*p(F,nf)*p(W,nw)*p(S,s)*p(d,3-nf-nw-s);
     a.push({nf,nw,s,mult,wt})
    }
   }return a
  }
  function formula(f){
   const u=d+F+W, t=u+S;
   if(mode!=="double")return [p(t,f)*p(d,3-f),f?BigInt(f*F)*p(t,f-1)*p(d,3-f):0n,f?BigInt(f*W)*p(t,f-1)*p(d,3-f):0n,f?BigInt(f*S)*p(t,f-1)*p(d,3-f):0n];
   const base=p(u,f),c=choose(f,2), extra=c?BigInt(c*S*d)*p(u,f-2):0n;
   const m=n=> (f?BigInt(f*n)*p(u,f-1):0n)+(f>=3?BigInt(c*S*d*(f-2)*n)*p(u,f-3):0n);
   return [base+extra,m(F),m(W),extra].map(z=>z*p(d,3-f))
  }
  for(let g=0;g<1<<es.length;g++)for(let q=0;q<3**N;q++){
   let a=[],h=q;for(let i=0;i<N;i++){a.push(h%3);h=Math.floor(h/3)}
   let deg=Array(N).fill(0),B=0,AA=0,bad=false;for(let k=0;k<es.length;k++)if(g&(1<<k)){let [i,j]=es[k];if(!a[i]||!a[j])bad=true;deg[i]++;deg[j]++;B++;AA+=+(a[i]===2&&a[j]===2)}
   if(bad)continue;
   const M=a.filter(Boolean).length,A=a.filter(v=>v===2).length;
   let mult=deg.reduce((v,k)=>v*BigInt(fct(3)/fct(3-k)),1n),w=mult*p(2,B)*p(aa,AA);
   const loc=a.map((v,i)=>v?local(3-deg[i]):[{nf:0,nw:0,s:0,mult:1,wt:p(d,3)}]);
   const L=a.map((v,i)=>v?formula(3-deg[i]):[p(d,3),0n,0n,0n]);
   let z=w*L.reduce((v,r)=>v*r[0],1n);
   for(const [i,m] of [1,M,A,B,AA].entries())y[i]+=z*BigInt(m);
   for(let k=1;k<=3;k++)for(let i=0;i<N;i++)y[4+k]+=w*L[i][k]*L.reduce((v,r,j)=>v*(j===i?1n:r[0]),1n);
   function rec(i,weight,sm,f,ww,s){
    if(i===N){orbits++;states+=sm;for(const [j,v] of [1,M,A,B,AA,f,ww,s].entries())x[j]+=weight*BigInt(v);return}
    for(const l of loc[i])rec(i+1,weight*l.wt,sm*BigInt(l.mult),f+l.nf,ww+l.nw,s+l.s)
   }
   rec(0,w,mult,0,0,0)
  }
  if(x.some((v,i)=>v!==y[i]))throw Error("partition mismatch "+N+mode+aa+" "+x+" "+y);
  const r={N,mode,aa,orbits,states:String(states),denominator:String(p(d,3*N)),Z:String(x[0]),moments:x.slice(1).map(String),means:x.slice(1).map(v=>Number(v)/Number(x[0]))};
  out.push(r)
 }
 return out
}
console.log(JSON.stringify(audit(),null,2));
