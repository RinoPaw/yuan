"use strict";
// node competition.cjs : fixed 8 paired dev keys, no arguments or dependencies.
function runCompetition() {
  const N=64, mask=63, modes=['Z','Q','E','C'];
  const sum=a=>a.reduce((x,y)=>x+y,0), mean=a=>sum(a)/a.length;
  const check=(ok,msg)=>{if(!ok)throw Error(msg)};
  function tape(key){
    let h=2166136261; for(const c of key)h=Math.imul(h^c.charCodeAt(0),16777619)>>>0;
    const word=()=>{h=(h+0x6D2B79F5)>>>0; let t=Math.imul(h^(h>>>15),1|h);
      t^=t+Math.imul(t^(t>>>7),61|t);return(t^(t>>>14))>>>0};
    const pick=n=>{const lim=4294967296-4294967296%n;let x;do{x=word()}while(x>=lim);return x%n};
    const init=Array.from({length:N},(_,i)=>+(i<24));for(let i=N-1;i>0;i--){let j=pick(i+1);[init[i],init[j]]=[init[j],init[i]]}
    const signs=init.map(()=>pick(2)?1:-1);
    const events=Array.from({length:8192},()=>[pick(64),pick(2),word()/4294967296]);
    return {init,signs,events};
  }
  const contacts=x=>sum(x.map((v,i)=>v*x[(i+1)&mask]));
  const blocks=x=>x.map((_,i)=>{let c=0;for(let j=0;j<8;j++)c+=x[(i+j)&mask];return c});
  const moment=x=>sum(x.map((v,i)=>v*i))&mask;
  function ledger(mode,{init,signs,events}){
    let x=init.slice(), e=signs.slice(), flow=Array(N).fill(0), touched=Array(N).fill(false);
    const b0=blocks(init), p0=moment(init), counts={illegal:0,declined:0,accepted:0,single:0,joint:0};
    let U=null,D=null,k128=null,totalV=0,ns=0;
    for(let tick=1;tick<=events.length;tick++){
      const [i,joint,u]=events[tick-1], i1=(i+1)&mask,i2=(i+2)&mask,i3=(i+3)&mask;
      const ok=joint ? x[i]===x[i3]&&x[i1]===x[i2]&&x[i]!==x[i1] : x[i]!==x[i1];
      if(!ok)counts.illegal++;
      else{
        const bonds=joint?[i,i2]:[i], dirs=bonds.map(b=>x[b]?1:-1), y=x.slice();
        for(const b of bonds){y[b]^=1;y[(b+1)&mask]^=1}
        const dc=contacts(y)-contacts(x);
        const weight=mode==='C'?Math.min(1,4**dc):1;
        const legal=m=>m!=='Q'||!!joint;
        if(!legal(mode)||(mode==='E'&&!bonds.every((b,j)=>e[b]===dirs[j]))||u>=weight)counts.declined++;
        else{
          const back=y.slice(), e2=e.slice(), eback=e.slice();
          bonds.forEach((b,j)=>{
            const b1=(b+1)&mask, rev=y[b]?1:-1;
            check(rev===-dirs[j],'reverse displacement');
            flow[b]+=dirs[j];touched[b]=touched[b1]=true;
            back[b]^=1;back[b1]^=1;
            if(mode==='E'){e2[b]*=-1;check(e2[b]===rev,'reverse credit');eback[b]=-e2[b]}
          });
          check(back.every((v,i)=>v===x[i])&&eback.every((v,i)=>v===e[i]),'inverse');
          if(mode==='C')check(weight/Math.min(1,4**(-dc))===4**dc,'ratio');
          x=y;e=e2;counts.accepted++;counts[joint?'joint':'single']++;
          check(sum(x)===24&&x.every((v,i)=>v-init[i]===flow[(i-1)&mask]-flow[i]),'mass/local flux');
          if(mode==='Q')check(moment(x)===p0,'dipole');
          if(mode==='E')check(e.every((v,i)=>(signs[i]-v)/2===flow[i]),'credit ledger');
          if(counts.accepted===128){U=mean(touched.map(t=>+!t));D=mean(blocks(x).map((v,i)=>(v-b0[i])**2));k128=tick}
        }
      }
      if(tick>4096&&tick%256===0){totalV+=mean(blocks(x).map(v=>(v-3)**2));ns++}
    }
    check(counts.accepted+counts.illegal+counts.declined===8192&&counts.single+counts.joint===counts.accepted&&ns===16,'clock');
    return {mode,...counts,k128,U,D,V:totalV/ns};
  }
  const rows=[];
  for(let seed=0;seed<8;seed++){
    const t=tape('yuan/LEO-2351/dev/'+seed);const r={seed};
    for(const m of modes)r[m]=ledger(m,t);rows.push(r);
  }
  function test(name,metric,pairs,threshold){
    const vs=pairs.map(([a,b])=>{
      const vals=rows.map(r=>r[a][metric]===null||r[b][metric]===null?null:r[a][metric]-r[b][metric]);
      const m=vals.includes(null)?null:mean(vals),pos=vals.filter(v=>v!==null&&v>0).length;
      return {contrast:a+'-'+b,mean:m,positive:pos,ok:m!==null&&m>=threshold&&pos>=7};
    });
    return {name,metric,threshold,vs,verdict:vs.every(v=>v.ok)?'RETAIN_DEV':'ELIMINATE'};
  }
  return {rows,tests:[test('Q','U',[['Q','Z'],['Q','E']],0.05),test('E','D',[['Z','E'],['C','E']],0.25),test('C','V',[['C','Z'],['C','E']],0.50)],invariants:'PASS'};
}
if(typeof module!=='undefined' && require.main===module)console.log(JSON.stringify(runCompetition(),null,2));
