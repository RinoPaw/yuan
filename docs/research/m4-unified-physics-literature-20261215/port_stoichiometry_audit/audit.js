// Exact static graph/port enumeration. No kinetic rate evaluation or dynamics.
function audit(parallel) {
 const fail=(ok,msg)=>{if(!ok)throw Error(msg)};
 const zeros=()=>[0,0,0,0];
 const ids=[0,1,2], rows=[];
 function local(ports,done){
   const free=ids.filter(p=>ports[p]===0);
   const fill=(x,k)=>{if(k===free.length){done(x.slice());return}const p=free[k];if(x[p]===3){fill(x,k+1);return}for(const v of [0,1,2]){x[p]=v;fill(x,k+1)}x[p]=0};
   fill(ports.slice(),0);
   for(let a=0;a<free.length;a++)for(let b=a+1;b<free.length;b++){const x=ports.slice();x[free[a]]=x[free[b]]=3;fill(x,0)}
 }
 for(let a=0;a<3;a++)for(let b=0;b<3;b++){
   function match(p,x,y,n){
     if(p===3){
       const outer=a?local:(v,fn)=>fn(v);
       const inner=b?local:(v,fn)=>fn(v);
       outer(x,X=>inner(y,Y=>rows.push([a,b,...X,...Y])));
       return
     }
     match(p+1,x,y,n);
     if(a&&b&&(parallel||!n))for(const q of ids)if(!y[q]){
       x[p]=4+q;y[q]=4+p;match(p+1,x,y,n+1);x[p]=y[q]=0;
     }
   }
   match(0,[0,0,0],[0,0,0],0);
 }
 const key=x=>x.join(",");
 const dict=new Map(rows.map(x=>[key(x),x]));
 fail(dict.size===rows.length,"duplicate state");
 const at=(i,p)=>2+3*i+p;
 function counts(x){
   const degree=[0,0],nf=[0,0],nw=[0,0],ns=[0,0];
   for(let i=0;i<2;i++)for(const p of ids){
     const v=x[at(i,p)];
     fail(x[i]!==0||!v,"empty slot occupied");
     if(v>=4){degree[i]++;fail(x[1-i]!==0&&x[at(1-i,v-4)]===4+p,"nonreciprocal edge")}
     if(v===1)nf[i]++;if(v===2)nw[i]++;if(v===3)ns[i]++;
   }
   fail(ns.every(n=>n===0||n===2),"S stoichiometry");
   fail(degree[0]===degree[1]&&(parallel||degree[0]<=1),"bond degree");
   const A=Number(x[0]===2)+Number(x[1]===2);
   return {M:Number(x[0]>0)+Number(x[1]>0),A,B:degree[0],AA:x[0]===2&&x[1]===2?degree[0]:0,F:nf[0]+nf[1],W:nw[0]+nw[1],S:(ns[0]+ns[1])/2,degree,D:degree[0]>=2?A:0}
 }
 function events(x){
   const out=[];
   const add=(k,kind,patch,w=zeros(),cf=0,cs=0,i=-1)=>{
     const y=x.slice();for(const [j,v] of patch)y[j]=v;
     out.push({k,kind,y,w,cf,cs,i})
   };
   for(let i=0;i<2;i++){
     const v=x[i],p=ids.map(j=>x[at(i,j)]);
     if(!v){add("M"+i,"material",[[i,1]],[1,0,0,0]);continue}
     if(v===1&&p.every(z=>!z))add("M"+i,"material",[[i,0]],[-1,0,0,0]);
     for(const j of ids){
       for(const l of [1,2])if(p[j]===0||p[j]===l){
         const w=zeros(),sign=p[j]===0?1:-1;w[l]=sign;
         add("L"+i+j+l,"ligand",[[at(i,j),sign===1?l:0]],w)
       }
       if((v===1&&p[j]===1)||(v===2&&p[j]===2)){
         const sign=v===1?1:-1;
         add("F"+i+j,"fuel",[[i,3-v],[at(i,j),3-p[j]]],zeros(),sign,0,i)
       }
     }
     for(let j=0;j<3;j++)for(let k=j+1;k<3;k++)if((p[j]===0&&p[k]===0)||(p[j]===3&&p[k]===3)){
       const sign=p[j]===0?1:-1;
       add("S"+i+j+k,"medium",[[at(i,j),sign===1?3:0],[at(i,k),sign===1?3:0]],[0,0,0,sign])
     }
     if(p.includes(3))add("C"+i,"catalysis",[[i,3-v]],zeros(),0,v===1?1:-1,i);
   }
   if(x[0]&&x[1]){
     const has=ids.some(p=>x[at(0,p)]>=4);
     for(const p of ids)for(const q of ids){
       const a=at(0,p),b=at(1,q);
       if(!x[a]&&!x[b]&&(parallel||!has))add("B"+p+q,"bond",[[a,4+q],[b,4+p]]);
       if(x[a]===4+q&&x[b]===4+p)add("B"+p+q,"bond",[[a,0],[b,0]]);
     }
   }
   fail(new Set(out.map(e=>e.k)).size===out.length,"duplicate event key");
   return out;
 }
 const types={},denseTypes={},deltaTypes={};let total=0,denseStates=0,denseFuel=0,denseS=0,activeCross=0;
 for(const x of rows){
   const X=counts(x);if(X.degree[0]>=2)denseStates++;
   for(const e of events(x)){
     total++;types[e.kind]=(types[e.kind]||0)+1;
     fail(dict.has(key(e.y)),"missing destination");
     const Y=counts(e.y);
     const inv=events(e.y).filter(r=>r.k===e.k&&key(r.y)===key(x));
     fail(inv.length===1,"inverse count");
     const r=inv[0];fail(e.cf===-r.cf&&e.cs===-r.cs&&e.w.every((v,j)=>v===-r.w[j]),"reverse ledger");
     // Symbolic energy features: exact difference and reverse by independently counted state.
     const Z=counts(r.y);for(const k of ["A","B","AA","F","W","S"])fail(Y[k]-X[k]===-(Z[k]-Y[k]),"energy delta inverse");
     fail(Y.M-X.M===e.w[0]&&Y.F-X.F===e.w[1]-e.cf&&Y.W-X.W===e.w[2]+e.cf&&Y.S-X.S===e.w[3],"material ledger");
     fail(Y.A-X.A===e.cf+e.cs,"activation ledger");
     let cross=0;
     if(e.kind==="bond")for(let i=0;i<2;i++)if(x[i]===2)cross+=Number(Y.degree[i]>=2)-Number(X.degree[i]>=2);
     const df=e.i>=0&&X.degree[e.i]>=2?e.cf:0,ds=e.i>=0&&X.degree[e.i]>=2?e.cs:0;
     fail(ds===0&&Y.D-X.D===df+ds+cross,"dense activation ledger");
     if(df)denseFuel++;if(ds)denseS++;if(cross)activeCross++;
     if(X.degree[0]>=2)denseTypes[e.kind]=(denseTypes[e.kind]||0)+1;
     deltaTypes[cross]=(deltaTypes[cross]||0)+1;
   }
 }
 fail(rows.length===(parallel?9601:8929),"state count");
 return {parallel,states:rows.length,directedEvents:total,undirectedEventPairs:total/2,types,denseStates,denseFuelEvents:denseFuel,denseSActivationEvents:denseS,activeDegreeCrossEvents:activeCross,denseSourceTypes:denseTypes,activeCrossHistogram:deltaTypes};
}
console.log(JSON.stringify([audit(false),audit(true)],null,2));
