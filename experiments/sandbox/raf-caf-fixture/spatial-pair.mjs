/* WATCH-0721: deterministic spatial S2 wiring fixture (no RNG).
 * node spatial-pair.mjs. Scope: closed 2x2/8x8/32x32; no motion, bath or elapsed time.
 * Tokens x/X and y/Y are inactive/active orientations, preinstalled for this fixture.
 * Active opposite orientation in Moore neighborhood (excluding reacting endpoints)
 * adds two to BOTH directions, X basal adds one; Y basal off. Shared neighbor
 * F may activate x/y, becoming W; reverse needs an active X/Y and neighboring W.
 * Native toy amplitudes inherited from startup-rates: forward A, reverse 4A.
 * Pass: exhaustive 2x2 initial/inverse and exact integer LDB, all stocks and
 * spectators; 8/32 fixed catalytic startup, basal-only and no-basal controls.
 * This tests spatial wiring and retained turnover accounting only.
 */
function verifySpatial() {
  const need=(v,m)=>{if(!v)throw Error(m);};
  const out=[];
  function neighbors(n,i) {
    const x=i%n,y=Math.floor(i/n),rows=[];
    for(let dy=-1;dy<=1;dy++)for(let dx=-1;dx<=1;dx++){
      if(!dx&&!dy)continue;
      const u=x+dx,v=y+dy;
      if(u>=0&&u<n&&v>=0&&v<n)rows.push(v*n+u);
    }
    return rows;
  }
  function event(n,s,i,j,basal,coupling) {
    const a=s[i],b=s[j];
    if(!neighbors(n,i).includes(j)||!("xXyY".includes(a)))return null;
    const forward=a===a.toLowerCase();
    if(b!==(forward?"F":"W"))return null;
    const partner=a.toLowerCase()==="x"?"Y":"X";
    const c=neighbors(n,i).some(k=>k!==j&&s[k]===partner);
    const m=(a.toLowerCase()==="x"?basal:0)+coupling*Number(c);
    if(!m)return null;
    const target=s.slice();
    target[i]=forward?a.toUpperCase():a.toLowerCase();
    target[j]=forward?"W":"F";
    return {target,rate:m*(forward?1:4),c};
  }
  function invariant(s) {
    const count=(p)=>s.filter(x=>p.includes(x)).length;
    return [count("xX"),count("yY"),count("FW"),count("XY")-count("W")].join();
  }
  function check(n,s,i,j,b,c) {
    const q=event(n,s,i,j,b,c);
    if(!q)return null;
    const r=event(n,q.target,i,j,b,c);
    need(r && r.target.every((v,k)=>v===s[k]) && r.c===q.c,"reverse/unchanged spectator");
    const forward=s[i]===s[i].toLowerCase();
    need(forward?r.rate===4*q.rate:q.rate===4*r.rate,"exact EQ LDB");
    need(invariant(s)===invariant(q.target),"stock/accounting");
    need(q.target.every((v,k)=>k===i||k===j||v===s[k]),"spectator write");
    return q;
  }
  let cases=0,support=0;
  const supportByMode=[0,0,0,0];
  for(let mask=0;mask<16;mask++){
    const s=[mask&1?"X":"x",mask&2?"Y":"y",mask&4?"W":"F",mask&8?"W":"F"];
    for(const b of [0,1])for(const c of [0,2])
      for(const i of [0,1])for(const j of [2,3]){
        cases++;
        if(check(2,s,i,j,b,c)) {support++;supportByMode[2*b+Number(c>0)]++;}
      }
  }
  // Second batch; first fixed census prediction failed (see WATCH-0751-FIRST-FAIL.md).
  need(cases===256&&support===56&&supportByMode.join()==="0,16,16,24","paired support census");
  out.push("2x2 candidates="+cases+" legal="+support+" support-by-mode="+supportByMode+" exact-LDB=PASS conservation=PASS");
  for(const n of [8,32]){
    const i=n+1,j=i+1,f=i+n,g=f+1;
    const s=Array(n*n).fill(".");
    s[i]="x";s[j]="y";s[f]="F";s[g]="F";
    need(!check(n,s,i,f,0,2)&&!check(n,s,j,g,0,2),"no-basal startup");
    const x=check(n,s,i,f,1,2);
    need(x&&x.rate===1,"X basal startup");
    need(!check(n,x.target,j,g,1,0),"uncoupled negative control");
    const y=check(n,x.target,j,g,1,2);
    need(y&&y.rate===2&&y.c,"X supports Y");
    const xr=check(n,y.target,i,f,1,2);
    need(xr&&xr.rate===12&&xr.c,"Y supports X with symmetric scaling");
    need(!check(n,x.target,j,f,1,2),"W cannot fuel a forward conversion");
    out.push(n+"x"+n+" startup=1 X-to-Y=2 Y-to-X=12(reverse) inventory=PASS LDB=PASS");
  }
  return out;
}
function runPersistence() {
  // WATCH-0821: frozen closed-stock development trajectory; no bath or motion.
  // Same 2x2 geometry/rates, tiled at four-site pitch within 8/32. Eight
  // 16-ticket-per-site blocks. Coupling 2 vs 0, both X basal=1, same initial
  // x/y/F/F, common separate proposal and acceptance xorshift32 dev words.
  // Uniform native toy pair selection and max rate 12 null-ticket clock.
  // Report block Y births/deaths, net conversions, joint occupancy. Evidence
  // sought: Y birth after prior decay in both late blocks (7/8), coupling-on
  // at both scales, no births off. This only means reversible late turnover.
  // Stop immediately at conservation error; otherwise never expand horizon.
  const logs=[];
  for(const n of [8,32])for(const coupling of [0,2]){
    let x=0x53320821,y=0x0821ca7a;
    const next=(s)=>{s^=s<<13;s^=s>>>17;s^=s<<5;return s>>>0;};
    let b=Array(n*n).fill(".");
    for(let i=0;i<n;i+=4)for(let j=0;j<n;j+=4){
      const k=i*n+j;b[k]="x";b[k+1]="y";b[k+n]="F";b[k+n+1]="F";
    }
    const start=b.filter(a=>a==="F").length;
    let births=0,deaths=0,net=0;
    const decay=new Set(), stats=[];
    const dirs=[[-1,-1],[-1,0],[-1,1],[0,-1],[0,1],[1,-1],[1,0],[1,1]];
    for(let block=0;block<8;block++){
      let joint=0,renew=0,tb=0,td=0;
      for(let step=0;step<16*n*n;step++){
        x=next(x); // index is decoded from high uniform bits
        const k=x>>>(n===8?26:22);
        const d=dirs[(x>>>12)&7],u=k%n+d[1],v=Math.floor(k/n)+d[0];
        y=next(y);
        if(u<0||u>=n||v<0||v>=n)continue;
        const j=v*n+u,a=b[k],f=b[j];
        if(!"xXyY".includes(a))continue;
        const forward=a===a.toLowerCase();
        if(f!==(forward?"F":"W"))continue;
        let c=0;
        const partner=a.toLowerCase()==="x"?"Y":"X";
        for(const [dr,dc] of dirs){
          const rr=Math.floor(k/n)+dr,cc=k%n+dc,t=rr*n+cc;
          if(rr>=0&&rr<n&&cc>=0&&cc<n&&t!==j&&b[t]===partner)c=1;
        }
        const amp=Number(a.toLowerCase()==="x")+coupling*c;
        if(y/4294967296>=amp*(forward?1:4)/12)continue;
        b[k]=forward?a.toUpperCase():a.toLowerCase();b[j]=forward?"W":"F";
        net+=forward?1:-1;
        if(a==="y"){births++;tb++;if(decay.has(k))renew++;}
        if(a==="Y"){deaths++;td++;decay.add(k);}
        if(net<0||net>start)throw Error("closed ledger bound");
      }
      const w=b.filter(a=>a==="W").length,f=b.filter(a=>a==="F").length;
      const active=b.filter(a=>a==="X"||a==="Y").length;
      if(w!==net||active!==net||f+w!==start)throw Error("closed ledger");
      for(let i=0;i<n;i+=4)for(let j=0;j<n;j+=4){const k=i*n+j;if(b[k]==="X"&&b[k+1]==="Y")joint++;}
      stats.push([tb,td,renew,joint,net]);
    }
    if(!coupling&&births)throw Error("uncoupled Y birth");
    logs.push(JSON.stringify({n,coupling,births,deaths,net,stats}));
  }
  return logs;
}
if(typeof console!=="undefined")for(const line of (globalThis.process?.argv?.includes("--persistence")?runPersistence():verifySpatial()))console.log(line);
