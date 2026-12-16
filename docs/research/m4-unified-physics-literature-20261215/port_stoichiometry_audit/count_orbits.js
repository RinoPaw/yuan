// Simple graph counts, with exact port-permutation orbit counts, no dynamics.
function falling(n,d){let x=1;for(let k=0;k<d;k++)x*=n-k;return x}
const bin=(n,k)=>k<0||k>n?0:falling(n,k)/falling(k,k);
const local=(f,labelled)=>labelled?3**f+(f>=2?bin(f,2)*3**(f-2):0):bin(f+2,2)+bin(f,2);
function counts(n){
 let all=[0,0],byOccupied=[];
 for(let k=0;k<=n;k++){
  const edges=[];for(let i=0;i<k;i++)for(let j=i+1;j<k;j++)edges.push([i,j]);
  let subtotal=[0,0];
  for(let mask=0;mask<2**edges.length;mask++){
   let d=Array(k).fill(0);
   edges.forEach(([i,j],e)=>{if((mask>>e)&1){d[i]++;d[j]++}});
   if(d.some(x=>x>3))continue;
   subtotal[0]+=d.reduce((a,x)=>a*falling(3,x)*local(3-x,true),1)*2**k;
   subtotal[1]+=d.reduce((a,x)=>a*local(3-x,false),1)*2**k;
  }
  subtotal=subtotal.map(v=>v*bin(n,k));byOccupied.push({k,labelled:subtotal[0],portPermutationOrbits:subtotal[1]});
  all=all.map((v,i)=>v+subtotal[i]);
 }
 return {slots:n,labelled:all[0],portPermutationOrbits:all[1],byOccupied};
}
console.log(JSON.stringify([2,3,4].map(counts),null,2));
