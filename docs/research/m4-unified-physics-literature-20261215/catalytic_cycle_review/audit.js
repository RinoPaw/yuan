// Exact square cycle algebra; no dynamics.
function audit(){
 const params=[[1,1,2,1],[2,3,3,2],[1,1,1,1],[2,3,4,6],[1,1,1,2]],results=[];
 for(const [u,v,a,b] of params){
  const rows=[];let witness=null;
  for(let n=1;n<=5;n++){
   const E=[];for(let i=0;i<n;i++)for(let j=i+1;j<n;j++)E.push([i,j]);
   let graphs=0,squares=0,nonzero=0,balanced=0,cliques=0,p3graphs=0,maxAbs=0;
   for(let mask=0;mask<1<<E.length;mask++){
    graphs++;const adj=Array(n).fill(0);
    E.forEach(([i,j],k)=>{if(mask&(1<<k)){adj[i]|=1<<j;adj[j]|=1<<i}});
    let p3=false;for(let i=0;i<n;i++)for(let j=i+1;j<n;j++)for(let k=j+1;k<n;k++){
     const m=Number(!!(adj[i]&(1<<j)))+Number(!!(adj[i]&(1<<k)))+Number(!!(adj[j]&(1<<k)));if(m===2)p3=true;
    }
    let clique=true,seen=0;
    for(let i=0;i<n;i++)if(!(seen&(1<<i))){
     let group=1<<i,last=0;while(last!==group){last=group;for(let j=0;j<n;j++)if(group&(1<<j))group|=adj[j]}
     for(let j=0;j<n;j++)if(group&(1<<j))if((adj[j]|(1<<j))!==group)clique=false;
     seen|=group;
    }
    if(clique===p3)throw Error("independent graph characterization mismatch");
    cliques+=+clique;p3graphs+=+p3;
    let bad=0;
    const count=x=>{let c=0;while(x){c+=x&1;x>>=1}return c};
    for(let i=0;i<n;i++)for(let j=i+1;j<n;j++)for(let x=0;x<1<<n;x++)if(!(x&((1<<i)|(1<<j)))){
     squares++;const ni=count(x&adj[i]),nj=count(x&adj[j]),e=Number(!!(adj[i]&(1<<j)));
     const f=k=>u+a*k,r=k=>v+b*k;
     const lhs=f(ni)*f(nj+e)*r(nj)*r(ni+e),rhs=f(nj)*f(ni+e)*r(ni)*r(nj+e);
     if(lhs!==rhs){bad++;nonzero++;maxAbs=Math.max(maxAbs,Math.abs(Math.log(lhs/rhs)));if(!witness)witness={n,edges:E.filter((_,k)=>mask&(1<<k)),i,j,x,ni,nj,lhs,rhs,affinity:Math.log(lhs/rhs)}}
    }
    if(!bad)balanced++;
    if((bad===0)!==(a*v===b*u||clique))throw Error("cycle characterization mismatch");
   }
   rows.push({n,graphs,squares,nonzero,balanced,cliques,p3graphs,maxAbs});
  }
  results.push({params:[u,v,a,b],rows,witness})
 }
 return results
}
console.log(JSON.stringify(audit(),null,2));
