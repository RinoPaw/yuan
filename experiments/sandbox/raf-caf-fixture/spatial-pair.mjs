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
if(typeof console!=="undefined")for(const line of verifySpatial())console.log(line);
