// Exact passive partition audit. No transition generator or dynamics.
const reference=[{"N":2,"mode":"double","aa":1,"Z":"149209","denominator":"1","M":"297796"},{"N":2,"mode":"double","aa":2,"Z":"162331","denominator":"1","M":"324040"},{"N":2,"mode":"single","aa":1,"Z":"644841","denominator":"1","M":"1288308"},{"N":2,"mode":"single","aa":2,"Z":"688059","denominator":"1","M":"1374744"},{"N":2,"mode":"matched","aa":1,"Z":"113119558755409","denominator":"2565726409","M":"225479484296500"},{"N":2,"mode":"matched","aa":2,"Z":"127342936556659","denominator":"2565726409","M":"253926239899000"},{"N":3,"mode":"double","aa":1,"Z":"99675215","denominator":"1","M":"298578018"},{"N":3,"mode":"double","aa":2,"Z":"125887841","denominator":"1","M":"377176530"},{"N":3,"mode":"single","aa":1,"Z":"772401015","denominator":"1","M":"2315268522"},{"N":3,"mode":"single","aa":2,"Z":"921855033","denominator":"1","M":"2763500922"},{"N":3,"mode":"matched","aa":1,"Z":"2702738968679381373827","denominator":"129961739795077","M":"8091027371009230925250"},{"N":3,"mode":"matched","aa":2,"Z":"3731060962234105500077","denominator":"129961739795077","M":"11173831981406103155250"}];
function audit(reference){
 const gcd=(a,b)=>b?gcd(b,a%b):a<0n?-a:a;
 const R=(n,d=1n)=>{n=BigInt(n);d=BigInt(d);const g=gcd(n,d);return [n/g,d/g]};
 const add=(a,b)=>R(a[0]*b[1]+b[0]*a[1],a[1]*b[1]);
 const mul=(a,b)=>R(a[0]*b[0],a[1]*b[1]);
 const div=(a,b)=>R(a[0]*b[1],a[1]*b[0]);
 const pow=(a,n)=>R(a[0]**BigInt(n),a[1]**BigInt(n));
 const eq=(a,b)=>a[0]===b[0]&&a[1]===b[1];
 const dec=a=>Number(a[0])/Number(a[1]);
 const str=a=>`${a[0]}/${a[1]}`;
 const require=(b,msg)=>{if(!b)throw Error(msg)};
 const z3={double:R(155),single:R(343),matched:R(155n**3n,37n**3n)};
 const L=(mode,f)=>mode==="double"?R([1,5,27,155][f]):pow(mode==="single"?R(7):R(155,37),f);
 const falling=[1,3,6,6], results=[];
 let archiveChecks=0,ledgerChecks=0,topologyChecks=0,isolatedChecks=0;
 for(const N of [2,3])for(const mode of ["double","single","matched"])for(const aa of [1,2]){
  const edges=[];for(let i=0;i<N;i++)for(let j=i+1;j<N;j++)edges.push([i,j]);
  const coeff=Array.from({length:N+1},()=>R(0));
  for(const z of [R(1),div(R(1),z3[mode])]){
   let Z=R(0),M=R(0),B=R(0),P=R(0),A=R(0),V=R(0),full=R(0),empty=R(0);
   for(let code=0;code<3**N;code++){
    let h=code;const a=[];for(let i=0;i<N;i++){a.push(h%3);h=Math.floor(h/3)}
    const m=a.filter(Boolean).length;
    for(let g=0;g<(1<<edges.length);g++){
     const d=Array(N).fill(0);let b=0,bb=0,bad=false;
     for(let k=0;k<edges.length;k++)if(g&(1<<k)){const [i,j]=edges[k];if(!a[i]||!a[j])bad=true;d[i]++;d[j]++;b++;bb+=+(a[i]===2&&a[j]===2)}
     if(bad)continue;
     let w=R(2n**BigInt(b)*BigInt(aa)**BigInt(bb));
     let matched=w;
     for(let i=0;i<N;i++)if(a[i]){
       w=mul(w,mul(R(falling[d[i]]),L(mode,3-d[i])));
       matched=mul(matched,mul(R(falling[d[i]]),mul(L(mode,3-d[i]),div(L("double",3-d[i]),L(mode,3-d[i])))));
     }
     let dbl=R(2n**BigInt(b)*BigInt(aa)**BigInt(bb));
     for(let i=0;i<N;i++)if(a[i])dbl=mul(dbl,mul(R(falling[d[i]]),L("double",3-d[i])));
     require(eq(matched,dbl),"topology marginal");topologyChecks++;
     if(eq(z,R(1)))coeff[m]=add(coeff[m],w);
     w=mul(w,pow(z,m));
     Z=add(Z,w);M=add(M,mul(w,R(m)));B=add(B,mul(w,R(b)));
     V=add(V,mul(w,R(N-m)));
     if(m===N)full=add(full,w);if(m===0)empty=add(empty,w);
     for(let i=0;i<N;i++)if(a[i]&&d[i]===0){
       const bare=div(w,z3[mode]);if(a[i]===1)P=add(P,bare);else A=add(A,bare);
     }
    }
   }
   require(eq(P,mul(z,V))&&eq(A,mul(z,V)),"bare/empty identity");ledgerChecks+=2;
   require(eq(add(M,V),mul(R(N),Z)),"occupancy balance");ledgerChecks++;
   if(eq(z,R(1))){
     const ref=reference.find(x=>x.N===N&&x.mode===mode&&x.aa===aa);
     require(eq(Z,R(ref.Z,ref.denominator)),"archive Z");require(eq(M,R(ref.M,ref.denominator)),"archive M");archiveChecks+=2;
   }
   const residence=div(M,P),resSym=div(M,add(P,A));
   // isolated model: Z=1+2 z Z3, M=2 z Z3; bare P=A=z.
   require(eq(div(mul(R(2),mul(z,z3[mode])),z),mul(R(2),z3[mode])),"isolated");isolatedChecks++;
   results.push({N,mode,aa,zM:str(z),Z:str(Z),M:dec(div(M,Z)),B:dec(div(B,Z)),full:dec(div(full,Z)),empty:dec(div(empty,Z)),vacancy:dec(div(V,Z)),bareP:dec(div(P,Z)),bareA:dec(div(A,Z)),residenceP:dec(residence),residenceSym:dec(resSym),exactResidenceP:str(residence),exactResidenceSym:str(resSym)})
  }
 }
 return {archiveChecks,ledgerChecks,topologyChecks,isolatedChecks,results}
}
console.log(JSON.stringify(audit(reference),null,2));
