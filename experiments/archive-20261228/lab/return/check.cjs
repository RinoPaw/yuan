const M=require('./engine.js'),D=require('./data.js'),a=require('assert'),check=require('./check.json')
let tested=0,errors=[];
for(let id=0;id<8;id++){
 for(let mode of ['batch','frozen','now','batch3','frozen3','nomem','no_prune']){
 const g=new M.Run({map:id,mode:mode.match(/^[a-z]+/)[0],width:mode.endsWith(3)?3:7,prune:mode!=='no_prune',memory:mode!=='nomem'},D)
 const r=g.at(480);
 for(let key of ['yy','nn']){
  const method=key=='yy'?['nomem','no_prune'].includes(mode)?mode:'yuan':mode;
  if(key=='nn'&&['nomem','no_prune'].includes(mode))continue
  let target=check.find(x=>+x.seed===83261001+id&&x.method==method),total=r[key].total,back=r[key].back;
  if(Math.abs(total-target.total)>1e-6||Math.abs(back-target.returns)>1e-6)errors.push([id,method,total-target.total,back-target.returns]);
  if(method=='yuan'){
    const trace=g.events.filter(e=>!['keep','refit'].includes(e.op)).map(e=>[e.t,e.op,e.slot,e.before.g,e.after.g]);a.deepStrictEqual(trace,JSON.parse(target.events))
    if(id==1&&mode=='batch')console.log('events',trace)
  }
  tested++
 }
 }
}
console.log(tested,'checks',errors)
a.equal(errors.length,0)
