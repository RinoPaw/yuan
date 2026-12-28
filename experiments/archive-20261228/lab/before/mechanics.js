function simulate(g,pl,food,scenario){
 let weights=scenario==='neutral'?[0,0,0,0]:g.slice(0,4),log=[];
 for(let t=0;t<pl.length;t++){
  let [i,u]=pl[t],v=weights[i],prob=1/(1+Math.exp(-v)),eat=u<prob;
  let good=food[i]*(scenario==='reverse'&&t>=12?-1:1)>0;
  let reward=eat?(good?1:-1):0,r=scenario==='silent'?0:reward;
  if(scenario!=='frozen')weights[i]=Math.max(-5,Math.min(5,v+g[4]+g[5]*v+g[6]*r+g[7]*v*r));
  log.push({i,t,prob,eat,reward,ok:eat===good,after:weights[i],weights:[...weights]})
 }return log
}
const tones=['#17876e','#c38519','#8b61b2','#cf5a4c'];
