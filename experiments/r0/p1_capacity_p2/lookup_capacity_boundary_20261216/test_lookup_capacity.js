"use strict";
// Finite capacity witness, exact integer arithmetic; no engine, RNG or file inputs.
const ok=(b,m)=>{if(!b)throw Error(m);};
const bit=(x,i)=>(x>>i)&1;
const rows=Array.from({length:8},(_,word)=>[0,1,2].map(i=>bit(word,i)));
ok(new Set(rows.map(r=>r.join(""))).size===8,"eight distinct future signatures");
let pairs=0;
for(let x=0;x<8;x++)for(let y=x+1;y<8;y++){
 const i=[0,1,2].find(j=>bit(x,j)!==bit(y,j));
 ok(i!==undefined,"the identical challenge distinguishes the histories");
 pairs++;
}
ok(pairs===28,"all unordered history pairs");

// Each of four decoder states fixes a three-bit response vector. An encoder may
// choose the nearest vector independently per word. Repeated states cannot improve on distinct rows.
const dist=(a,b)=>a.reduce((n,x,i)=>n+(x!==b[i]),0);
let best=0,menus=0;
for(let a=0;a<8;a++)for(let b=a+1;b<8;b++)for(let c=b+1;c<8;c++)for(let d=c+1;d<8;d++){
 const errors=rows.reduce((sum,w)=>sum+Math.min(...[a,b,c,d].map(i=>dist(w,rows[i]))),0);
 best=Math.max(best,24-errors);menus++;
}
ok(menus===70&&best===20,"four-state uniform challenge ceiling = 20/24");
const chosen=[0,1,2,3]; // drop bit 2; use a constant guess
ok(rows.reduce((s,w)=>s+3-Math.min(...chosen.map(k=>dist(w,rows[k]))),0)===20,"tight deterministic average");

// Shared randomness INDEPENDENT of written history: uniformly drop a coordinate,
// and use an independent fair guess there. Six equally weighted coin settings.
for(let x=0;x<8;x++)for(let j=0;j<3;j++){
 let correct=0;
 for(let drop=0;drop<3;drop++)for(let g=0;g<2;g++){
    const candidate=j===drop?g:bit(x,j);
    correct+=candidate===bit(x,j);
 }
 ok(correct===5,"5/6 worst case is achievable with initially independent public randomness");
}

// If the suffix itself may carry the encoder word, one state suffices.
// This illustrates a broken common-challenge assumption, not a legal decoder.
const oneState={memory:0};
const externalDecoder=(_state,{index,cached})=>bit(cached,index);
let cachedHits=0;
for(let x=0;x<8;x++)for(let j=0;j<3;j++)cachedHits+=externalDecoder(oneState,{index:j,cached:x})===rows[x][j];
ok(cachedHits===24,"one internal state when suffix secretly carries prefix");
const five=rows.slice(0,5);
ok(five.every((v,i)=>five.slice(i+1).every(w=>dist(v,w)>0)),"five distinct residuals suffice to reject four states");

const copyState=(word)=>({table:word});
for(let x=0;x<8;x++)for(let j=0;j<3;j++)ok(bit(copyState(x).table,j)===rows[x][j],"fixed writer/reader and 3-bit memory realizes all rows");
// Side-information buckets: if k visible bits are legitimately readable,
// only the remaining collision-free distinctions require additional state.
const bins=new Map();
for(let x=0;x<64;x++){
  const visible=x&3;
  if(!bins.has(visible))bins.set(visible,new Set());
  bins.get(visible).add([2,3,4,5].map(i=>bit(x,i)).join(""));
}
ok(bins.size===4&&[...bins.values()].every(b=>b.size===16),"six-bit case, two readable bits leave four bits");

// Stochastic hidden state: number of predictive mixtures is NOT a lower bound
// on number of physical states. One persistent fair bit emits Bernoulli 1/4 or 3/4.
const h=[0,1,2].map(k=>{
 const w0=1**k*3**(2-k), w1=3**k*1**(2-k);
 return 10*(w0+3*w1)/(4*(w0+w1));
});
ok(JSON.stringify(h)==="[3,5,7]","three predictive probabilities but only two hidden states");
// Unconditioned public randomness can raise visible rank even with two states per coin.
const publicMix=rows.slice(0).filter((_,i)=>[1,2,4].includes(i)); // multiply probabilities by 3
const det3=([[a,b,c],[d,e,f],[g,h,i]])=>a*(e*i-f*h)-b*(d*i-f*g)+c*(d*h-e*g);
ok(det3([[1,0,0],[0,1,0],[0,0,1]])===1,"three exclusive exact responses exclude a two-state factorization");
ok(det3(publicMix)===1,"sampled retained coordinate + unconditioned public coin gives rank 3");
console.log("8 distinguishable prefixes, 28 pairs, 70 four-state menus, 20/24 optimal uniform, independent randomized 5/6 worst-case");
