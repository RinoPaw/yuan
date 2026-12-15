// Symbolic local rate identities; no generator or dynamics.
function audit(){
 const gcd=(a,b)=>b?gcd(b,a%b):Math.abs(a),R=(a,b=1)=>{const g=gcd(a,b);return[a/g,b/g]},mul=(a,b)=>R(a[0]*b[0],a[1]*b[1]),add=(a,b)=>R(a[0]*b[1]+b[0]*a[1],a[1]*b[1]),eq=(a,b)=>a[0]===b[0]&&a[1]===b[1],inv=a=>R(a[1],a[0]),min1=a=>a[0]<=a[1]?a:R(1),str=a=>a.join("/");
 const req=(b,m)=>{if(!b)throw Error(m)};
 const conditions=[{mode:"double",EQ:[R(2),R(2),R(2)],DRIVE:[R(3),R(1),R(2)]},{mode:"single",EQ:[R(2),R(2),R(2)],DRIVE:[R(3),R(1),R(2)]},{mode:"matched",EQ:[R(54,37),R(54,37),R(10,37)],DRIVE:[R(81,37),R(27,37),R(10,37)]}];
 const counts={tuples:0,ldb:0,eqClock:0,bathSum:0,passiveProjection:0,passivePartition:0,originalEQGroups:0,originalDriveGroups:0,originalDriveMismatch:0};
 const rows=[];
 for(const c of conditions){
  const z=c.EQ[0],off=min1(inv(z));
  const ref=a=>[mul(off,a),off],orig=a=>[min1(a),min1(inv(a))];
  const sum=z=>add(z[0],z[1]);req(eq(sum(c.EQ),sum(c.DRIVE)),"sum");counts.bathSum++;
  const clock={};
  for(const bath of ["EQ","DRIVE"]){
   const [F,W,S]=c[bath],a=orig(F),b=orig(W),ar=ref(F),br=ref(W);
   for(const [pair,w] of [[a,F],[b,W],[ar,F],[br,W]]){req(eq(pair[0],mul(w,pair[1])),"ldb");counts.ldb++}
   if(bath==="EQ")for(const [x,y] of [[a,ar],[b,br]])for(let j=0;j<2;j++){req(eq(x[j],y[j]),"eqclock");counts.eqClock++}
   const groups=new Map();
   for(let f=0;f<=3;f++)for(let s=0;s<=(c.mode==="double"?Math.min(1,Math.floor(f/2)):f);s++){
    const r=f-s*(c.mode==="double"?2:1);
    for(let n=0;n<=r;n++)for(let nf=0;nf<=n;nf++)for(const act of ["P","A"]){
     const nw=n-nf,v=r-n,k=[f,s,n].join(",");
     counts.tuples++;
     const origExit=add(mul(R(nf),a[1]),mul(R(nw),b[1])),origEnter=mul(R(v),add(a[0],b[0]));
     const refExit=add(mul(R(nf),ar[1]),mul(R(nw),br[1])),refEnter=mul(R(v),add(ar[0],br[0]));
     req(eq(refExit,mul(R(n),off))&&eq(refEnter,mul(R(v),mul(off,sum(c.EQ)))),"project");counts.passiveProjection++;
     if(!groups.has(k))groups.set(k,{enter:str(origEnter),exits:new Set()});
     const g=groups.get(k);req(g.enter===str(origEnter),"orig insert");g.exits.add(str(origExit));
    }
   }
   const mismatch=[...groups].filter(([k,g])=>g.exits.size>1).length;
   if(bath==="EQ"){req(mismatch===0,"EQ");counts.originalEQGroups+=groups.size}else{counts.originalDriveGroups+=groups.size;counts.originalDriveMismatch+=mismatch}
   clock[bath]={origOnF:str(a[0]),origOffF:str(a[1]),origOnW:str(b[0]),origOffW:str(b[1]),refOnF:str(ar[0]),refOnW:str(br[0]),refOff:str(off),groups:groups.size,mismatch,combinedOrigOn:str(add(a[0],b[0])),combinedRefOn:str(add(ar[0],br[0]))};
  }
  // static passive ligand partition at fixed degree, based on independent colored multinomial enumeration.
  const fact=n=>[1,1,2,6][n],choose=(n,k)=>fact(n)/fact(k)/fact(n-k),pow=(a,n)=>{let q=R(1);for(let i=0;i<n;i++)q=mul(q,a);return q};
  const partition=(f,[F,W,S])=>{let Z=R(0);for(let s=0;s<=(c.mode==="double"?Math.min(1,Math.floor(f/2)):f);s++){let used=s*(c.mode==="double"?2:1),r=f-used;for(let i=0;i<=r;i++)for(let j=0;j<=r-i;j++){const m=choose(f,used)*choose(r,i)*choose(r-i,j);Z=add(Z,mul(R(m),mul(pow(S,s),mul(pow(F,i),pow(W,j)))))}}return Z};
  for(let f=0;f<=3;f++){req(eq(partition(f,c.EQ),partition(f,c.DRIVE)),"cut partition");counts.passivePartition++}
  rows.push({mode:c.mode,clock,partition:[0,1,2,3].map(f=>str(partition(f,c.EQ)))})
 }
 return {counts,rows}
}
console.log(JSON.stringify(audit(),null,2));
