// Static channel multiplicity audit; no rates or dynamics.
function audit(N){
 const check=(b,m)=>{if(!b)throw Error(m)};
 const es=[];for(let i=0;i<N;i++)for(let j=i+1;j<N;j++)es.push([i,j]);
 const ids=[0,1,2],pair=(i,j)=>es.findIndex(e=>e[0]===Math.min(i,j)&&e[1]===Math.max(i,j));
 const degree=(g,i)=>es.reduce((n,e,k)=>n+Number(!!(g&(1<<k))&&e.includes(i)),0);
 const key=(a,g,l)=>[g,...a,...l.flat()].join(",");
 const factorial=n=>n===0?1:n*factorial(n-1);
 const choose=(n,k)=>k<0||k>n?0:factorial(n)/factorial(k)/factorial(n-k);
 const falling=d=>factorial(3)/factorial(3-d);
 const rows=new Map();
 for(let g=0;g<1<<es.length;g++)for(let code=0;code<3**N;code++){
  let t=code,a=[];for(let i=0;i<N;i++){a.push(t%3);t=Math.floor(t/3)}
  if(a.some((v,i)=>!v&&degree(g,i)))continue;
  function rec(i,l,w){
   if(i===N){const k=key(a,g,l);check(!rows.has(k),"duplicate");rows.set(k,{a:a.slice(),g,l:l.map(x=>x.slice()),w});return}
   if(!a[i]){rec(i+1,[...l,[0,0,0]],w);return}
   const d=degree(g,i),f=3-d;
   for(let s=0;s<=1;s++)for(let F=0;F<=f-2*s;F++)for(let W=0;W<=f-2*s-F;W++){
    let rem=f-2*s;
    let mult=falling(d)*(s?choose(f,2):1)*choose(rem,F)*choose(rem-F,W);
    rec(i+1,[...l,[F,W,s]],w*mult)
   }
  }
  rec(0,[],1);
 }
 const at=(i,p)=>3*i+p, vac=(r,i)=>3-degree(r.g,i)-r.l[i][0]-r.l[i][1]-2*r.l[i][2];
 function representative(r){
  const p=Array(3*N).fill(0),used=Array(N).fill(0);
  for(let k=0;k<es.length;k++)if(r.g&(1<<k)){
   const [i,j]=es[k],u=used[i]++,v=used[j]++;
   p[at(i,u)]=4+at(j,v);p[at(j,v)]=4+at(i,u);
  }
  for(let i=0;i<N;i++)for(let k=0;k<3;k++)for(let n=0;n<r.l[i][k]*(k===2?2:1);n++)p[at(i,used[i]++)]=k+1;
  return {a:r.a.slice(),p};
 }
 function project(x){
  let g=0,l=Array.from({length:N},()=>[0,0,0]);
  for(let i=0;i<N;i++)for(let u of ids){
   const v=x.p[at(i,u)];
   if(v>=4){const j=Math.floor((v-4)/3);check(j!==i&&x.p[v-4]===4+at(i,u),"nonreciprocal");g|=1<<pair(i,j)}
   else if(v)l[i][v-1]+=v===3?.5:1;
  }
  return key(x.a,g,l)
 }
 function add(m,k,n=1){if(n)m.set(k,(m.get(k)||0)+n)}
 function micro(x){
  const out=new Map(),a=x.a,p=x.p;
  const emit=(k,ap,pp)=>{let y={a:a.slice(),p:p.slice()};for(const [i,v] of ap)y.a[i]=v;for(const [j,v] of pp)y.p[j]=v;add(out,k+"|"+project(y))};
  for(let i=0;i<N;i++){
   const v=a[i],q=ids.map(j=>p[at(i,j)]);
   if(!v){emit("M",[[i,1]],[]);continue}
   if(v===1&&q.every(z=>!z))emit("M",[[i,0]],[]);
   for(let j of ids){
    for(let l of [1,2])if(!q[j]||q[j]===l)emit(l===1?"F":"W",[],[[at(i,j),q[j]?0:l]]);
    if((v===1&&q[j]===1)||(v===2&&q[j]===2))emit("R",[[i,3-v]],[[at(i,j),3-q[j]]])
   }
   for(let j=0;j<3;j++)for(let k=j+1;k<3;k++)if((!q[j]&&!q[k])||(q[j]===3&&q[k]===3))emit("S",[],[[at(i,j),q[j]?0:3],[at(i,k),q[j]?0:3]]);
   if(q.includes(3))emit("C",[[i,3-v]],[])
  }
  for(const [i,j] of es)if(a[i]&&a[j]){
   const has=ids.some(u=>p[at(i,u)]>=4&&Math.floor((p[at(i,u)]-4)/3)===j);
   for(let u of ids)for(let v of ids){
    const h=at(i,u),k=at(j,v);
    if(!has&&!p[h]&&!p[k])emit("B",[],[[h,4+k],[k,4+h]]);
    if(p[h]===4+k&&p[k]===4+h)emit("B",[],[[h,0],[k,0]])
   }
  }
  return out
 }
 function macro(r){
  const out=new Map();
  const emit=(kind,n,ap=[],lp=[],gp=r.g)=>{
   if(!n)return;
   const a=r.a.slice(),l=r.l.map(x=>x.slice());for(const [i,v] of ap)a[i]=v;for(const [i,j,v] of lp)l[i][j]+=v;
   add(out,kind+"|"+key(a,gp,l),n)
  };
  for(let i=0;i<N;i++){
   const a=r.a[i],v=vac(r,i),[F,W,S]=r.l[i];
   if(!a){emit("M",1,[[i,1]]);continue}
   if(a===1&&v===3)emit("M",1,[[i,0]]);
   for(let j=0;j<2;j++){emit(j?"W":"F",v,[],[[i,j,1]]);emit(j?"W":"F",r.l[i][j],[],[[i,j,-1]])}
   emit("S",v*(v-1)/2,[],[[i,2,1]]);emit("S",S,[],[[i,2,-1]]);
   const sign=a===1?1:-1;
   emit("R",sign===1?F:W,[[i,3-a]],[[i,0,-sign],[i,1,sign]]);
   emit("C",S,[[i,3-a]])
  }
  for(let k=0;k<es.length;k++){
   const [i,j]=es[k];if(!r.a[i]||!r.a[j])continue;
   emit("B",r.g&(1<<k)?1:vac(r,i)*vac(r,j),[],[],r.g^(1<<k))
  }
  return out
 }
 function permute(x,i,u,v){
  const m=Array.from({length:3*N},(_,j)=>j);
  [m[at(i,u)],m[at(i,v)]]=[m[at(i,v)],m[at(i,u)]];
  const p=x.p.slice();for(let j=0;j<p.length;j++)p[m[j]]=x.p[j]>=4?4+m[x.p[j]-4]:x.p[j];
  return {a:x.a,p}
 }
 function equal(a,b){return a.size===b.size&&[...a].every(([k,v])=>b.get(k)===v)}
 let microstates=0,events=0,transitions=0,matches=0,permutations=0,dense=0,mixed=0,denseFuel=0;const kinds={},Q=new Map();
 for(const [k,r] of rows){
  microstates+=r.w;
  const d=r.a.map((a,i)=>a?degree(r.g,i):-1);
  if(d.some(x=>x>=2))dense+=r.w;
  if(d.some(x=>x>=2)&&d.some(x=>x>=0&&x<2))mixed+=r.w;
  const q=macro(r),x=representative(r);
  check(project(x)===k,"representation");
  check(equal(q,micro(x)),"macro vs micro");
  for(let i=0;i<N;i++)if(r.a[i])for(let u=0;u<2;u++){const y=permute(x,i,u,u+1);check(project(y)===k&&equal(q,micro(y)),"permutation");permutations++}
  for(const [e,n] of q){
   const [kind,target]=e.split("|");
   check(rows.has(target)&&Number.isInteger(n)&&n>0,"target");
   events+=r.w*n;matches+=n;transitions++;kinds[kind]=(kinds[kind]||0)+r.w*n
  }
  for(let i=0;i<N;i++)if(d[i]>=2)denseFuel+=r.w*(r.a[i]===1?r.l[i][0]:r.l[i][1]);
  Q.set(k,q)
 }
 for(const [k,q] of Q)for(const [e,n] of q){const [kind,target]=e.split("|");check(rows.get(k).w*n===rows.get(target).w*Q.get(target).get(kind+"|"+k),"reverse multiplicity")}
 check(microstates===(N===2?8929:1612873)&&rows.size===(N===2?925:39303),"state totals");
 if(N===2)check(events===82936,"prior event total");
 return {N,microstates,orbits:rows.size,events,transitions,matches,permutations,kinds,dense,mixed,denseFuel}
}
console.log(JSON.stringify([audit(2),audit(3)],null,2));
