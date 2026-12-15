// Static local hazard moment audit, not a simulator.
function audit(){
 const Q=11988,req=(b,msg)=>{if(!b)throw Error(msg)},c2=n=>n*(n-1)/2,edges=[[0,1],[0,2],[1,2]],result=[];
 const rate=(a,b=1)=>{const x=Q*a/b;req(Number.isInteger(x),"rate integer");return x};
 const conditions=[["double",2,1,2,1,3,1,1,1,2,1],["single",2,1,2,1,3,1,1,1,2,1],["matched",54,37,54,37,81,37,27,37,10,37]];
 function local(f,dbl){
  const out=[];for(let s=0;s<=(dbl?Math.min(1,Math.floor(f/2)):f);s++)for(let F=0;F<=f-(dbl?2:1)*s;F++)for(let W=0;W<=f-(dbl?2:1)*s-F;W++)out.push([F,W,s,f-(dbl?2:1)*s-F-W]);return out;
 }
 function hist(){return {negative:0,zero:0,positive:0,min:null,max:null}}
 function put(h,x){h[x<0?"negative":x>0?"positive":"zero"]++;h.min=h.min===null?x:Math.min(x,h.min);h.max=h.max===null?x:Math.max(x,h.max)}
 for(const c of conditions)for(const bath of ["EQ","DRIVE"])for(const clock of ["original","common"]){
  const [mode,ef,efd,ew,ewd,df,dfd,dw,dwd,ss,sd]=c,dbl=mode==="double",span=dbl?2:1;
  const F=bath==="EQ"?[ef,efd]:[df,dfd],W=bath==="EQ"?[ew,ewd]:[dw,dwd],S=[ss,sd];
  const original=([a,b])=>[a>=b?Q:rate(a,b),a>=b?rate(b,a):Q];
  const common=([a,b])=>[rate(efd*a,ef*b),rate(efd,ef)];
  const [aF,bF]=(clock==="original"?original:common)(F),[aW,bW]=(clock==="original"?original:common)(W),[aS,bS]=original(S);
  const h={fuelBirth:hist(),fuelLossJ0:hist(),fuelLossJ1:hist(),fuelBirthDerivative:hist(),bondForwardFuelDerivative:hist(),bondReverseFuelDerivative:hist(),bondForwardSDerivative:hist(),bondReverseSDerivative:hist()};
  let states=0,fuelEvents=0,bondEvents=0,checks=0;
  for(let mask=0;mask<8;mask++){
   const d=[0,0,0],missing=[],present=[];for(let k=0;k<3;k++){const [i,j]=edges[k];if(mask&(1<<k)){d[i]++;d[j]++;present.push([i,j])}else missing.push([i,j])}
   const loc=d.map(x=>local(3-x,dbl));
   const B=v=>missing.reduce((s,[i,j])=>s+v[i]*v[j],0);
   const D=(a,j1)=>present.reduce((s,[i,j])=>s+(j1&&a[i]&&a[j]?1:2),0); // scale by 4
   const exchangeB=(l,v)=>{
    let ans=0,base=B(v);
    for(let i=0;i<3;i++){
     const [F,W,S,V]=l[i];
     for(const [n,dx] of [[V*aF,-1],[V*aW,-1],[F*bF,1],[W*bW,1],[(dbl?c2(V):V)*aS,-span],[S*bS,span]])if(n){let w=v.slice();w[i]+=dx;ans+=n*(B(w)-base)}
    }
    return ans
   };
   const chem=(l,a)=>{const t=[0,0,0,0];for(let i=0;i<3;i++){const [F,W,S]=l[i];t[a[i]?1:0]+=a[i]?W:F;t[a[i]?3:2]+=S}return t};
   const exchangeChem=(l,v,a)=>{
    const t=[0,0,0,0];
    for(let i=0;i<3;i++){
     const [F,W,S]=l[i],V=v[i];
     t[a[i]?1:0]+=a[i]?V*aW-W*bW:V*aF-F*bF;
     t[a[i]?3:2]+=(dbl?c2(V):V)*aS-S*bS;
    }return t
   };
   for(const l0 of loc[0])for(const l1 of loc[1])for(const l2 of loc[2]){
    const l=[l0,l1,l2],v=l.map(x=>x[3]),base=B(v),ex=exchangeB(l,v);
    for(let bits=0;bits<8;bits++){
     states++;const a=[bits&1,(bits>>1)&1,(bits>>2)&1];
     for(let i=0;i<3;i++)if(!a[i]&&l[i][0]){
      fuelEvents++;const ll=l.map(x=>x.slice());ll[i][0]--;ll[i][1]++;
      const aa=a.slice();aa[i]=1;
      const db=B(ll.map(x=>x[3]))-base,dd0=D(aa,false)-D(a,false),dd1=D(aa,true)-D(a,true);
      const activeNeighbors=present.filter(([j,k])=>(j===i&&a[k])||(k===i&&a[j])).length;
      const response=exchangeB(ll,v)-ex,expected=(bW-bF)*missing.reduce((s,[j,k])=>s+(j===i?v[k]:k===i?v[j]:0),0);
      req(db===0&&dd0===0&&dd1===-activeNeighbors&&response===expected,"fuel identity");checks+=4;
      put(h.fuelBirth,db);put(h.fuelLossJ0,dd0);put(h.fuelLossJ1,dd1);put(h.fuelBirthDerivative,response)
     }
     for(const [i,j] of missing)if(v[i]&&v[j]){
      bondEvents++;const vv=v.slice();vv[i]--;vv[j]--;
      const ll=l.map(x=>x.slice());ll[i][3]--;ll[j][3]--;
      const prev=chem(l,a),post=chem(ll,a),p=exchangeChem(l,v,a),q=exchangeChem(ll,vv,a),expected=[0,0,0,0];
      for(const k of [i,j]){
       expected[a[k]?1:0]-=a[k]?aW:aF;
       expected[a[k]?3:2]-=aS*(dbl?v[k]-1:1)
      }
      for(let k=0;k<4;k++){req(post[k]===prev[k]&&q[k]-p[k]===expected[k],"bond identity");checks+=2;put(h[["bondForwardFuelDerivative","bondReverseFuelDerivative","bondForwardSDerivative","bondReverseSDerivative"][k]],q[k]-p[k])}
     }
    }
   }
  }
  result.push({mode,bath,clock,states,fuelEvents,bondEvents,checks,histograms:h,rateScale:Q,lossScale:4});
 }
 return result;
}
console.log(JSON.stringify(audit(),null,2));
