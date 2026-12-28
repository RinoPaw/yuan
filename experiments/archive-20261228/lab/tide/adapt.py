from pathlib import Path
s=Path('old-model.src').read_text()
s=s.replace('Only its observation adapter changes.','The experimental agent combines copies of that core.')
s=s.replace("'小型神经网络','你'","'小型神经网络','原版二阶','折扣二阶','无重启混合','你'").replace("'#d85041'","'#247d94','#9a603b','#898364','#d85041'").replace("'清','网','你'","'清','网','原','折','混','你'")
s=s.replace('class Agent{',Path('memory').read_text()+'class Agent{').replace('if(id===6)this.net=',"if(id===0||id===9)this.mix=new Adaptive(seed,id===0?.02:0);\n  if(id===6)this.net=").replace('if(this.id===6)return','if(this.mix)return this.mix.plan(options);\n  if(this.id===6)return').replace('[0,2,4,5]', '[2,4,5,7,8]').replace('if(plan.b)this.mind.learn',"""if(this.mix)this.mix.update(raw,y);
  else if(plan.b)this.mind.learn""").replace('if(this.id===3){','if(this.id===8)for(const row of this.mind.P)for(let k=0;k<row.length;k++)row[k]/=.9;\n  if(this.id===3){')
s=s.replace('human?8:7','human?11:10').replace('id===7?{j:-1}', 'id===10?{j:-1}').replace('plans[7].j','plans[10].j')
s=s.replace('const row=plans[0].b.rank[0];','const row=features(s.choices[plans[0].j].raw),post=g.agents[0].mix.summary(),prior=plans[0].prior;').replace('mu:g.agents[0].mind.mu.slice(),before:row.mean,after:dot(row.v,g.agents[0].mind.mu)','prior,post,before:dot(row,prior.mu),after:dot(row,post.mu)')
s=s.replace('return g.agents.map(a=>[a.sum,...', 'return g.agents.map(a=>[a.sum,a.history.slice(36,48).reduce((x,y)=>x+y.y,0),...')
s=s.replace('methods,Full,Basic,targets,goals','methods,Full,Basic,targets,goals,Adaptive')
Path('model.src').write_text(s)
