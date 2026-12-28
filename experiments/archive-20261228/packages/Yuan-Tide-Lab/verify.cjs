// Recreate the four paired experiments and compare all outputs to the frozen game data.
// Node.js 20+ with no dependencies. File writes only when given a new output directory.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {startRun,deal,commit,goals,methods}=require('./model.js');
const stored=require('./bench.json'), labels=['共振潮','晴海','逆流潮','错时逆流'];
const mean=a=>a.reduce((s,x)=>s+x,0)/a.length,r=x=>Math.round(x*10)/10,f=x=>x.toFixed(3);
const output=process.argv[2];
if(output)fs.mkdirSync(output);
const sample=[['海况','海图','方法','考察首航','全程','考察12航','窗口前','目标','达标']];
const brief=[['海况','方法','平均总分','目标达成局数','窗口均值','阿原胜','平局','阿原负','平均配对差','描述区间下界','描述区间上界']];
const turns=[['海图','航次','正确晶色方向','选岛','潮向','所选晶色','晶量','阻力','实收','事前平均预测','更新后估计','交互权重','新模型权重','潮向与晶色乘积系数']];
const learn=[['海图','反转前方向正确且幅度够大','新版首次连续三航末编号','常驻二阶首次连续三航末编号','折扣二阶首次连续三航末编号']];
const recheck=seq=>{for(let k=2;k<seq.length;k++)if(seq.slice(k-2,k+1).every(x=>x>=1))return k+1;return ''};
for(let m=0;m<4;m++){
 let rows=[];
 for(let seed=2001;seed<=2100;seed++){
  const g=startRun(seed,m===3?0:m),split=m===3?24+(seed*17)%25:36;
  const tracks=[[],[],[]];let before=false;
  while(g.i<72){
   deal(g);
   const s=g.next.s;
   assert(g.next.plans.every(a=>a.j>=0&&a.j<3));
   assert(s.choices.every(c=>c.raw.length===4));
   if(m===3&&g.i>=split)s.p*=-1;
   commit(g,m===2);
   if(g.i<=24)assert.equal(g.agents[5].sum,g.agents[7].sum);
   if(m===2){
    const row=g.logs.at(-1),value=row.post.mu[5],a=s.choices[row.chosen[0]];
    assert(Math.abs(g.agents[0].mix.components.reduce((sum,v)=>sum+v.p,0)-1)<1e-10);
    assert(g.agents[0].mix.components.length<=8);
    turns.push([seed,g.i,s.p,a.name,...a.raw,row.gains[0],f(row.before),f(row.after),f(row.post.interaction),f(row.post.recent),f(value)]);
    if(g.i===36)before=value*s.p>=1;
    if(g.i>36)[value,g.agents[7].mind.mu[5],g.agents[8].mind.mu[5]].forEach((v,i)=>tracks[i].push(v*s.p));
   }
  }
  if(m===2)learn.push([seed,+before,...tracks.map(recheck)]);
  const totals=g.agents.map(a=>[a.sum,...[[split,split+12],[0,split]].map(([l,h])=>r(a.history.slice(l,h).reduce((s,x)=>s+x.y,0)))]);
  rows.push(totals);
  for(let j=0;j<10;j++){
   const v=totals[j],target=goals[m===3?2:m];
   assert(v.every((x,k)=>Math.abs(x-stored[m][seed-2001][j][k])<1e-5),'Mismatch '+[m,seed,j]);
   sample.push([labels[m],seed,methods[j],split+1,...v,target,+(v[0]>=target)])
  }
 }
 for(let j=0;j<10;j++){
  let dif=rows.map(row=>row[0][0]-row[j][0]),d=mean(dif),half=1.984*Math.sqrt(dif.reduce((s,x)=>s+(x-d)**2,0)/9900);
  brief.push([labels[m],methods[j],f(mean(rows.map(row=>row[j][0]))),rows.filter(row=>row[j][0]>=goals[m===3?2:m]).length,f(mean(rows.map(row=>row[j][1]))),dif.filter(x=>x>0).length,dif.filter(x=>x===0).length,dif.filter(x=>x<0).length,f(d),f(d-half),f(d+half)])
 }
 console.log(labels[m],'100 paired maps passed.');
}
for(let i=0;i<100;i++)for(let j=0;j<10;j++)assert.equal(stored[0][i][j][2],stored[2][i][j][2]);
console.log('Recovery, defined after inspecting results. Number meeting threshold within 12, within 36, median (non-recovery coded 37).');
for(let j=2;j<=4;j++){
 const v=learn.slice(1).map(x=>x[j]||37).sort((a,b)=>a-b);
 console.log(learn[0][j],v.filter(x=>x<=12).length,v.filter(x=>x<=36).length,(v[49]+v[50])/2)
}
console.log('Strong correct before reversal',learn.slice(1).filter(x=>x[1]).length);
if(output)for(const [name,arr] of Object.entries({summary:brief,scores:sample,turns,recovery:learn})){
 fs.writeFileSync(path.join(output,name+'.csv'),'\ufeff'+arr.map(row=>row.join(',')).join('\r\n')+'\r\n',{flag:'wx'})
}
