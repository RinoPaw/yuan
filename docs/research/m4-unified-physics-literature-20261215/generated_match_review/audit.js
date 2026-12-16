// Static graph match enumeration; no rates or dynamics.
function audit(){
 const results=[],req=(x,m)=>{if(!x)throw Error(m)};
 let contrast=null;
 for(let n=1;n<=6;n++){
  const E=[];for(let i=0;i<n;i++)for(let j=i+1;j<n;j++)E.push([i,j]);
  const idx=Array.from({length:n},()=>Array(n).fill(-1));E.forEach(([i,j],k)=>{idx[i][j]=idx[j][i]=k});
  const cnt=x=>{let k=0;while(x){k+=x&1;x>>=1}return k};
  const graphs=[],seen=new Map();
  for(let mask=0;mask<1<<E.length;mask++){
   const a=Array(n).fill(0);E.forEach(([i,j],k)=>{if(mask&(1<<k)){a[i]|=1<<j;a[j]|=1<<i}});
   const d=a.map(cnt),c=E.map(([i,j])=>cnt(a[i]&a[j]));
   let visited=0,parts=[];
   for(let i=0;i<n;i++)if(!(visited&(1<<i))){let q=1<<i,old=0;while(q!==old){old=q;for(let j=0;j<n;j++)if(q&(1<<j))q|=a[j]}parts.push(q);visited|=q}
   const targets=E.map(([i,j],k)=>!(mask&(1<<k))&&c[k]>0);
   for(let k=0;k<E.length;k++)if(!(mask&(1<<k))&&!contrast){const key=d.join(",")+"|"+k;const prev=seen.get(key);if(prev&&prev.c!==c[k])contrast={n,target:E[k],degrees:d,graphs:[{edges:E.filter((_,j)=>prev.mask&(1<<j)),common:prev.c},{edges:E.filter((_,j)=>mask&(1<<j)),common:c[k]}]};else if(!prev)seen.set(key,{mask,c:c[k]})}
   graphs.push({a,d,c,parts:parts.join(","),connected:parts.length===1,cap:d.every(x=>x<=3),targets})
  }
  for(const cap of [false,true]){
   const stats={n,cap,graphs:0,forwardPairs:0,forwardMatches:0,reverseMatches:0,frozen:0,connectedFrozen:0,birthsWithNewMatch:0,birthsWithNewTarget:0,birthsWithLossOther:0,birthsWithGainAndLoss:0,deltaPositive:0,deltaZero:0,deltaNegative:0,newOtherMatches:0,lostOtherMatches:0,newTargets:0,checks:0,exampleFrozen:null};
   const matches=graphs.map((g,m)=>{
    if(cap&&!g.cap)return null;
    return E.map(([i,j],k)=>!(m&(1<<k))&&(!cap||(g.d[i]<3&&g.d[j]<3))?g.a[i]&g.a[j]:0)
   });
   for(let m=0;m<graphs.length;m++){
    const g=graphs[m],before=matches[m];if(!before)continue;
    stats.graphs++;
    const reverse=E.reduce((s,_,k)=>s+((m&(1<<k))?g.c[k]:0),0),total=before.reduce((s,x)=>s+cnt(x),0);
    stats.forwardMatches+=total;stats.reverseMatches+=reverse;
    if(!total&&!reverse){stats.frozen++;if(g.connected&&n>1){stats.connectedFrozen++;if(!stats.exampleFrozen)stats.exampleFrozen=E.filter((_,k)=>m&(1<<k))}}
    for(let k=0;k<E.length;k++)if(before[k]){
     const [i,j]=E[k],next=m|(1<<k),gg=graphs[next],after=matches[next];
     req(after!==null,"cap");req(gg.parts===g.parts,"partition");req((gg.a[i]&gg.a[j])===before[k],"reverse witness");stats.checks+=3;
     let gain=0,loss=0,nt=0;
     for(let h=0;h<E.length;h++)if(h!==k){gain+=cnt(after[h]&~before[h]);loss+=cnt(before[h]&~after[h]);if(after[h]&&!before[h])nt++}
     const delta=after.reduce((s,x)=>s+cnt(x),0)-total;
     req(delta===gain-loss-cnt(before[k]),"ledger");stats.checks++;
     if(!cap){req(delta===g.d[i]+g.d[j]-3*g.c[k],"wedge delta");stats.checks++}
     stats.forwardPairs++;stats.newOtherMatches+=gain;stats.lostOtherMatches+=loss;stats.newTargets+=nt;
     stats.birthsWithNewMatch+=+(gain>0);stats.birthsWithNewTarget+=+(nt>0);stats.birthsWithLossOther+=+(loss>0);stats.birthsWithGainAndLoss+=+(gain>0&&loss>0);
     stats[delta>0?"deltaPositive":delta<0?"deltaNegative":"deltaZero"]++;
    }
   }
   req(stats.forwardMatches===stats.reverseMatches,"global reverse balance");stats.checks++;
   results.push(stats)
  }
 }
 return {results,contrast}
}
console.log(JSON.stringify(audit(),null,2));
