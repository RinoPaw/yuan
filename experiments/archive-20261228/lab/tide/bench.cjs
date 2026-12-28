const {startRun,deal,commit,runTrial,harvest,scenario,methods,targets}=require('./model');
const assert=require('node:assert/strict');
for (let mode=0;mode<3;mode++){
 const rows=[];
 for(let seed=1;seed<=40;seed++)rows.push(runTrial(seed,mode));
 console.log('mode',mode,'seed1',rows[0].map(a=>a[0]));
 for(let k=0;k<10;k++){
 let vals=rows.map(a=>a[k][0]),diffs=rows.map(a=>a[0][0]-a[k][0]);
 let mean=v=>v.reduce((a,b)=>a+b,0)/v.length;
 console.log(methods[k],mean(vals).toFixed(2),diffs.filter(x=>x>1e-5).length,diffs.filter(x=>Math.abs(x)<1e-5).length,'revisit',mean(rows.map(a=>a[k][1])).toFixed(2),'wins',vals.filter(x=>x>=require('./model').goals[mode]).length);
 }
}
