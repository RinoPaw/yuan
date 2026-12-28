const fs=require('node:fs'),assert=require('node:assert/strict');
const {startRun,deal,commit,runTrial,goals,Full,scenario,methods}=require('./model');
const raw=[[],[],[],[]],first=2001,round=x=>Math.round(10*x)/10;
for(let mode=0;mode<4;mode++){
 for(let seed=first;seed<first+100;seed++){
  let g=startRun(seed,mode===3?0:mode),split=mode===3?24+(seed*17)%25:36;
  while(g.i<72){
   deal(g);const s=g.next.s;
   if(mode===3&&g.i>=split)s.p*=-1;
   commit(g,false);
  }
  const data=g.agents.map(a=>[round(a.sum),round(a.history.slice(split,split+12).reduce((x,y)=>x+y.y,0)),round(a.history.slice(0,split).reduce((x,y)=>x+y.y,0))]);
  raw[mode].push(data);
  assert(data.flat().every(Number.isFinite));
  if(seed<first+3&&mode!==3){
   let h=startRun(seed,mode,true);
   for(let i=0;i<72;i++){
    deal(h);assert.deepEqual(h.next.s,scenario(seed,mode,i));
    for(let c of h.next.s.choices)assert.deepEqual(Object.keys(c),['name','raw','isle']);
    assert(h.next.plans[10].j===-1);
    h.next.plans[10].j=h.next.plans[0].j;commit(h);
    assert.equal(h.agents[10].sum,h.agents[0].sum);
    if(i<24)assert.equal(h.agents[7].sum,h.agents[5].sum);
    const m=h.agents[0].mix;
    assert(m.components.length<=8&&Math.abs(m.components.reduce((z,x)=>z+x.p,0)-1)<1e-9);
    if(i<36&&mode===2)assert.deepEqual(h.logs.at(-1).gains,JSON.parse(fs.readFileSync('verify'+seed+'.json'))[i]);
   }
   if(mode===0)fs.writeFileSync('verify'+seed+'.json',JSON.stringify(h.logs.map(x=>x.gains)))
   for(let k=0;k<10;k++)assert.equal(h.agents[k].sum,data[k][0]);
  }
 }
 const rows=raw[mode];console.log('mode',mode);
 for(let j=0;j<10;j++){
  const d=rows.map(r=>r[0][0]-r[j][0]),mean=a=>a.reduce((x,y)=>x+y,0)/a.length;
  const v=mean(d),sd=Math.sqrt(d.reduce((s,x)=>s+(x-v)**2,0)/99);
  console.log(methods[j],mean(rows.map(r=>r[j][0])).toFixed(2),d.filter(n=>n>0).length,d.filter(n=>n===0).length,rows.filter(r=>r[j][0]>=goals[mode===3?2:mode]).length,v.toFixed(2),(1.984*sd/10).toFixed(2),mean(rows.map(r=>r[j][1])).toFixed(2));
 }
}
assert.deepEqual(raw[0].map(r=>r.map(c=>c[2])),raw[2].map(r=>r.map(c=>c[2])));
fs.writeFileSync('bench.json',JSON.stringify(raw));
