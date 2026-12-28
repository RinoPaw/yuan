const {race}=require('./engine'),fs=require('fs');
const base=+process.argv[2]||1;
const avg=a=>a.reduce((u,v)=>u+v,0)/a.length;
const all=[];
for(let l=0;l<2;l++)for(let m of [2,0,1]){
 let a=Array.from({length:100},(_,k)=>race(base+k,m,l));all.push(a);
 console.log(l,m, 'mean & #wins',a[0].map((_,j)=>{let h=a.map(x=>x[j]);return [avg(h.map(x=>x[0])).toFixed(1),h.filter(x=>x[4]===3).length]}));
 console.log([1,2,3].map(j=>{let h=a.map(x=>x[0][j]).sort((a,b)=>a-b);return [h[10],h[20],h[35],h[50],h[80]]}));
}
fs.writeFileSync('measure-'+base+'.json',JSON.stringify(all))
