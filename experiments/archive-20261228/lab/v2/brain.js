const $=id=>document.getElementById(id),put=(id,s)=>{$(id).innerHTML=s};
const fixed=(n,k=1)=>n==null?'—':n.toFixed(k),sign=(n,k=1)=>n==null?'—':(n>0?'+':'')+fixed(n,k),pct=n=>n>0&&n<.0005?'＜0.1%':fixed(100*n,n>0&&n<.999?1:0)+'%';
const tideWord=t=>t===1?'涨潮':'退潮',crystal=h=>h===1?'红晶':'蓝晶';
const fmt=(n,k=1)=>fixed(n,k).replace(/\.0$/,'');
const mean=a=>a.reduce((s,v)=>s+v,0)/a.length,how=(a,s)=>a.rest?'补电':s.choices[a.j].name+(a.boost?'增幅':'');
function frameAt(i){
 if(i>=game.i&&game.next)return {...game.next,main:game.next.plans[0],person:game.human?game.next.plans.at(-1):null};
 return game.logs[min(game.i-1,i)]
}
const shown=()=>frameAt(pointer==null?game.i:pointer);
const recorded=()=>pointer!=null||finished();
const feedback=()=>recorded()?shown():game.logs.at(-1);
const selectedModel=p=>p.alive.find(x=>x.key===p.active);
const refName=x=>x.key.split(' ')[0]+' · 第 '+(x.born+1)+' 次采集起';
function focused(r){
 const p=r.main;
 if(look!==null)return p.options.find(a=>a.j===look.j&&a.boost===look.boost)||p;
 return p
}
function prediction(p,c){return dot(features(c.raw),p.prior.mu)}
function breakdown(p,choice){
 const row=p.b.rank.find(x=>x.i===choice),values=row.v.map((x,i)=>x*p.b.w[i]);
 return {row,values,bias:values[0],simple:values.slice(1,5).reduce((a,b)=>a+b,0),pairs:values.slice(5).reduce((a,b)=>a+b,0)}
}
function wireGraph(r,a){
 const p=r.main,rest=a.rest;
 const id=rest?p.options.filter(o=>!o.rest).sort((x,y)=>y.now-x.now)[0].j:a.j;
 const {row,values,bias,simple,pairs}=breakdown(p,id);
 const [t,h,m,d]=row.raw,full=p.b.w.length===11;
 const green='#67edbe',amber='#ffae7c',dim='#578282',ink='#d5eeeb',gold='#ffe38c';
 let edges='',nodes='',heads='';
 function connect(x,y,x2,y2,v,extra=''){
  const path=`M${x} ${y} C${x+(x2-x)*.47} ${y} ${x2-(x2-x)*.47} ${y2} ${x2} ${y2}`;
  const color=extra||(abs(v)<.0001?dim:v>0?green:amber);
  const w=abs(v)<.0001?1:min(4,1.1+.42*abs(v));
  edges+=`<path d="${path}" stroke="${color}" stroke-width="${w}" opacity="${v===0?.4:.64}"/>`;
  if(abs(v)>.0001)edges+=`<path class="pulse" d="${path}" stroke="${color}" stroke-width="${w+.6}" stroke-dasharray="5 55"/>`
 }
 function label(x,y,s,c,size=12,w=500){return `<text x="${x}" y="${y}" text-anchor="middle" font-size="${size}" font-weight="${w}" fill="${c}">${s}</text>`}
 function box(x,y,w,h,n,v,color=ink,style=0,doit='terms'){
  nodes+=`<g class="gNode" data-node="${doit}"><rect x="${x}" y="${y}" width="${w}" height="${h}" rx="8" fill="${style===2?'#344c4b':style?'#154e4a':'#163d41'}" stroke="${style===2?gold:style?green:'#386266'}"/>`+
   (n?label(x+w/2,y+17,n,'#b9d7d3',12)+label(x+w/2,y+36,v,color,15,720):label(x+w/2,y+h/2+5,v,color,14,630))+'</g>'
 }
 function tint(v){return abs(v)<.0001?ink:v>0?green:amber}
 ;[[40,'环境'],[162,'权重贡献'],[282,'采集估值'],[392,'当日规划']].forEach(([x,s])=>heads+=label(x,15,s,'#a3c6c5',12,600));
 const inputs=[tideWord(t),crystal(h),m+2+' 份', '阻力 '+(d+2)];
 inputs.forEach((s,i)=>{
  let y=29+44*i;
  box(2,y,77,33,'',s);
  connect(79,y+16,117,111,values[i+1]);
  if(full){
   let q=0;Full.edges.forEach((e,k)=>{if(k>4&&e.includes(i))q+=values[k]/2});
   connect(79,y+16,117,171,q)
  }
 });
 [bias,simple,pairs].forEach((v,i)=>{
  box(117,28+i*60,90,46,['基础值','单项','两两组合'][i],i===2&&!full?'未启用':sign(v,2),tint(v));
  if(i<2||full)connect(207,51+i*60,242,111,v)
 });
 box(242,88,80,46,row.name,sign(row.score,2),green,1);
 if(!rest)connect(322,111,351,51,a.now);
 box(351,28,86,46,rest?'补电':a.boost?'本航 ×1.6':'本航',sign(a.now,2),tint(a.now),0,'schedule');
 box(351,88,86,46,'后续航次',fixed(a.later,2),ink,0,'schedule');
 box(351,148,86,46,'合计',fixed(a.total,2),gold,2,'schedule');
 edges+='<path d="M394 74V88 M394 134V148" stroke="#a6d5cb" stroke-width="2"/>';
 nodes+=label(282,158,rest?'暂不采集':a.left<0?'电量不足':game.classic?'只看本航':'余电 '+a.left+' 格',gold,12,630);
 return `<svg class="wires" viewBox="0 0 439 204" role="img" aria-label="${row.name}的四项输入与模型分数。点按节点查看计算"><g fill="none">${edges}</g>${nodes}${heads}</svg>`
}
function explain(r,a){
 const p=r.main,s=r.frame;
 if(a.left<0)return '这条航线缺 '+(-a.left)+' 格电，无法出航。';
 if(look&&!(p.j===a.j&&p.boost===a.boost))return '试算'+how(a,s)+'。当日余程得分比原计划低 '+fmt(p.total-a.total,2)+'。';
 if(a.rest)return '留港补电，放弃本航采集。图中保留放弃的候选岛。';
 if(!s.i)return a.boost?'用 2 格额外电量换 1.6 倍收获，先试探晶色。':'首次出航，先抽一组权重试探。';
 const greedy=p.options.filter(x=>x.total!=null).sort((u,v)=>v.now-u.now)[0];
 if(greedy.now>a.now+.01)return '放弃眼前的 '+fmt(greedy.now-a.now)+' 点，换取后续更高的总分。';
 if(game.classic)return '用同一组权重为三岛打分，选择本航得分最高的岛。';
 return a.boost?'多用 2 格电，把本航收获放大到 1.6 倍。':s.phase===2?'今天的最后一航。明晨会按天气重新配电。':'普通采集后还剩 '+a.left+' 格电，后续航次可以继续使用。'
}
function flow(r){
 const p=r.main,a=focused(r),m=selectedModel(p),s=r.frame;
 const actions=[0,1,2].map(j=>p.options.filter(x=>x.j===j).sort((u,v)=>(v.total??-1e5)-(u.total??-1e5))[0]);
 if(p.options.some(x=>x.rest))actions.push(p.options.find(x=>x.rest));
 return `<button class="modelHead" data-tab="1"><span>抽中<b>${refName(m)}</b></span><span>权重 ${pct(m.p)}　›</span></button>
 <div class="key"><span><i></i>正贡献</span><span><i></i>负贡献</span><button id="weights" data-deep="1">${deep?"收起权重":"展开 "+p.b.w.length+" 项权重"}　${deep?"−":"＋"}</button></div>
 ${deep?fullGraph(r,a):wireGraph(r,a)}
 <div class="candTitle">${game.classic?"本航得分":"今日余程得分"}<span>点选试算　✓ 已选</span></div><div class="candidates">${actions.map(o=>`<button data-pick="${o.j}" data-b="${Number(o.boost)}" class="${a.j===o.j&&a.boost===o.boost?'sel':''}"><span>${p.j===o.j?'✓ ':''}${how(o,s)}</span><strong>${fixed(o.total,2)}</strong></button>`).join('')}</div>
 <div class="because"><b>${look?'试算':recorded()?'当时选择':'阿原选择'} · ${how(a,s)}</b>　${explain(r,a)}</div>`
}
function poolPanel(r){
 const p=r.main,after=r.post||null,prev=p.alive;
 const list=after?[...prev,...after.filter(v=>!prev.some(a=>a.key===v.key))]:prev;
 return `<div class="intro">按权重抽取一个模型，为全部航线打分。<br>线性模型看单项，交互模型也看两项的组合。</div>
 <div class="poolRow muted"><span>模型 / 首次采集</span><span>${after?'出航 → 回港':'抽取权重'}</span></div>
 ${list.map(x=>{let a=prev.find(z=>z.key===x.key),b=after?.find(z=>z.key===x.key);
 return `<button class="poolRow ${p.active===x.key?'hot':''}" data-model="${x.key}"><span>${p.active===x.key?'✓ ':''}${x.key}</span><s><i style="width:${(a?.p||0)*100}%"></i></s><b>${a?pct(a.p):'新建'}${after?' → '+(b?pct(b.p):'移除'):''}</b></button>`}).join('')}
 <div class="intro">✓ 为本航用到的模型。点任一行查看参数和不确定性。</div>`
}
function updatePanel(f){
 if(!f)return '<div class="intro blank">尚未收到反馈。点「下一航」，对比第一次预测和实际收获。</div>';
 const p=f.main,a=selectedModel(p),z=f.post.find(x=>x.key===a.key),y=f.receipts[0];
 if(y.base===null)return '<div class="intro blank">第 '+(f.frame.i+1)+' 航在港补电，没有采集数据。模型沿用上次的判断。</div>';
 const row=p.b.rank[0],v=row.v,pv=a.P.map(q=>dot(q,v)),den=1+dot(pv,v),err=y.base-row.mean;
 return `<div class="intro">第 ${f.frame.i+1} 航选中${row.name}。${y.boost?'增幅前收获用于学习，增幅后计入灯塔。':''}<br>抽中的${a.key}模型预测 ${fixed(row.mean,2)}，误差 ${sign(err,2)}。</div>
 <div class="poolRow muted"><span>参数</span><span>原值 → 更新值</span></div>
 ${v.map((v,i)=>`<div class="param"><span>${Full.terms[i]}</span><b>${sign(a.mu[i],2)}　→　${sign(a.mu[i]+err*pv[i]/den,2)}</b></div>`).join('')}
 <div class="intro">${z?'模型权重从 '+pct(a.p)+' 变为 '+pct(z.p)+'。':'更新后该模型未进入前八，已移除。'} <button class="textbtn" data-do="learn">查看更新过程 ›</button></div>`
}
function brain(){
 const r=shown(),f=feedback(),p=r.main;
 document.querySelectorAll('.tabs button').forEach((b,i)=>{b.classList.toggle('tabon',i===section);b.setAttribute('aria-pressed',i===section)});
 put('inside',section===0?flow(r):section===1?poolPanel(r):updatePanel(f));
 const b=f?.receipts[0],changed=f&&b.base!==null;
 put('last',`<button data-do="learn"><span>${f?'第 '+(f.frame.i+1)+' 航反馈':'等待首次反馈'}${changed?' · '+f.frame.choices[b.j].name:''}</span><span>${changed?'加权预测 · 增幅前 ›':f?'补电，模型未更新':'回港后自动更新'}</span></button>
 <div class="fbData">${['预测','实收','修正后'].map((s,i)=>`<div>${s} <b>${changed?fixed([f.before,b.base,f.after][i]):'—'}</b></div>`).join('<i>→</i>')}</div>`);
 $('turn').textContent=(pointer==null?'第 ':'回放第 ')+(r.frame.i+1)+' / 72 航';
 const end=min(game.i+1,LENGTH);
 $('scrub').max=end;$('scrub').value=r.frame.i+1;$('scrub').disabled=end===1;
 $('prev').disabled=!r.frame.i;$('next').disabled=r.frame.i>=end-1;
 $('backLive').hidden=pointer==null;
 $('jump').hidden=game.human||game.mode!==2||game.level===1||pointer!=null;
 $('jump').textContent=game.i<36?'快进到第 13 天 ›':game.i===36?'看反转后的收获 ›':'回看第 37 航 ›'
}


function fullGraph(r,a){
 const p=r.main,j=a.rest?p.options.filter(x=>!x.rest).sort((x,y)=>y.now-x.now)[0].j:a.j;
 const {row,values}=breakdown(p,j),N=values.length,height=383;
 const green='#77eaba',red='#ffac83',gray='#bed5d4';
 const signal=x=>Math.abs(x)<1e-6?'#688b8c':x<0?red:green;
 const at=(i)=>40+310*i/(N-1),fy=i=>44+(i+.5)*(height-62)/4,y0=(height+22)/2;
 const mkText=(x,y,t,c=gray,f=13,g=550)=>`<text x="${x}" y="${y+5}" fill="${c}" font-weight="${g}" font-size="${f}" text-anchor="middle">${t}</text>`;
 const box=(x,y,w,h,fill,stroke)=>`<rect x="${x}" y="${y-h/2}" width="${w}" height="${h}" rx="6" fill="${fill}" stroke="${stroke}"/>`;
 let edges='',blocks='';
 const edge=(x,y,xx,yy,v)=>{
  const m=(x+xx)/2,curve=`M${x} ${y}C${m} ${y} ${m} ${yy} ${xx} ${yy}`;
  edges+=`<path d="${curve}" stroke="${signal(v)}" stroke-width="${.9+min(2.6,abs(v)*.65)}" opacity="${v?.6:.32}"/>`;
  if(abs(v)>.1)edges+=`<path class="pulse" d="${curve}" stroke="${signal(v)}" stroke-width="2.6" stroke-dasharray="4 59"/>`
 };
 for(let i=0;i<4;i++){
  blocks+=box(1,fy(i),68,32,'#133f44','#407373')+mkText(35,fy(i),rawNames[i]+' '+sign(row.raw[i],0),'#f2fffe',13,650)
 }
 values.forEach((v,i)=>{
  const y=at(i),inputs=Full.edges[i];
  inputs.forEach(k=>edge(69,fy(k),131,y,v/inputs.length));
  edge(368,y,408,y0,v);
  blocks+=box(131,y,237,26,'#143c41',i===5?'#5fcca0':'#2d585d')+mkText(174,y,Full.terms[i],gray,12)+mkText(235,y,sign(row.v[i],0))+mkText(285,y,sign(p.b.w[i],2),'#f8fafa',13,650)+mkText(342,y,sign(v,2),signal(v),13,680)
 });
 const labels=[[35,'输入'],[174,'特征'],[235,'取值'],[285,'抽样权重'],[342,'贡献'],[438,'合计']].map(([x,n])=>mkText(x,10,n,gray,12)).join('');
 blocks+=box(408,y0,65,53,'#144f49',green)+mkText(440,y0-10,row.name)+mkText(440,y0+9,sign(row.score,2),green,15,710);
 return `<svg class="wires deep" viewBox="0 0 476 ${height}" role="img" aria-label="${N} 个特征和实际权重"><g fill="none">${edges}</g><g class="gNode" data-node="terms">${blocks}${labels}</g></svg><div class="formula">${a.rest?'留港补电，本航不采集。图中是放弃的候选岛。':a.left<0?'电量不足，无法执行。':`本航 ${fixed(a.now,2)}　＋　后续 ${fixed(a.later,2)}　＝　<b>${fixed(a.total,2)}</b>`}</div>`
}
