const {voyage,send,landTrip,features}=require('../v2/engine.js');
const fs=require('fs');
let g=voyage(1,2,0);
let trace=[];
while(g.i<72){
 send(g);landTrip(g)
 let {before,after,main,post,frame,receipts}=g.logs.at(-1)
 const pre=main.alive, m=main.b;
 const capture=pool=>pool.map(x=>({name:x.key,mass:x.p,mu:x.mu[5]||0,base:x.mu[0],pred:main.j>=0?x.mu.reduce((u,v,i)=>u+v*features(frame.choices[main.j].raw)[i],0):null}));
 let rec={n:g.i,pre:capture(pre),post:capture(post),w:m.w,mu:m.mu,f:frame.choices.map(c=>c.raw),islands:frame.choices.map(c=>c.name),tidePart:post.reduce((u,z)=>u+z.p*(z.mu[5]||0),0),before,after,base:receipts[0].base,reward:receipts[0].delta,active:main.active,plan:main.options.map(({j,boost,cost,now,rest,left,later,total})=>({j,boost,cost,now,rest,left,later,total})),j:main.j,charge:main.charge,boost:!!main.boost};
 trace.push(rec)
 if([36,37,38,39,40,41,42,43].includes(g.i))console.log(g.i,rec.tidePart,rec.post[0].name,rec.post[0].mass);
 if(g.i===37)console.log(JSON.stringify(rec,null,1));
}
fs.writeFileSync('trace.json',JSON.stringify(trace))
