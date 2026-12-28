'use strict';
let startState,actionCell,detector;
const saved=new Map(),workerCode=document.getElementById('core').textContent+
'\nself.onmessage=e=>{const {z,cut}=e.data,{w}=Branch.prepare(z);postMessage([Branch.run(z,w,null),Branch.run(z,w,cut)])}';
function resetPair(){
 pausePair();requestID++;if(worker)worker.terminate();worker=null;paired=null;point=0;
 $('launch').hidden=false;$('locate').hidden=true;$('launch').disabled=false;button('launch','fork','运行对照');$('pairedControls').hidden=true;$('evidence').hidden=true;
 if(page==='compare')setupPair()
}
function setupPair(){
 const z=get();startState=Branch.prepare(z);
 actionCell=mode==='other'?startState.other:z.h[mode==='old'?0:2].i;
 const name={new:'新甲',old:'旧甲',other:'邻居'}[mode];
 many('[data-cut]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.cut===mode)));
 txt('cutTitle','移走'+name);txt('statL','未移除');txt('statR','移除 '+startState.w.id[actionCell]+' 号');
 const left=startState.w.square(z.cx,z.cy,2),right=left.map(s=>s.i===actionCell?{...s,id:0,g:-1,r:0}:s);
 const marks=z.h.slice(0,3).map((v,i)=>({id:v.id,key:cc[i]}));
 Optics.show($('left'),{type:'pair',slots:left,marks,focus:startState.w.id[actionCell]});
 Optics.show($('right'),{type:'pair',slots:right,marks,cut:actionCell});
 txt('finding','两边从第 '+tick(z.h[2].born)+' 轮开始');
 txt('explain','青色是甲，琥珀色是乙。两边收到同一串随机事件。运行后，看哪个世界还能造出与旧乙功能和材料类别都相同的部件。')
}
many('[data-cut]').forEach(b=>b.onclick=()=>{mode=b.dataset.cut;resetPair()});
function acceptPair(key,data){
 saved.set(key,data);paired=data;worker?.terminate();worker=null;$('launch').hidden=true;$('locate').hidden=false;
 $('pairedControls').hidden=false;point=0;pairScene();if(still)endPair();else if(page==='compare')playPair()
}
function launch(){
 pausePair();const key=which+'-'+mode;
 if(saved.has(key))return acceptPair(key,saved.get(key));
 const id=++requestID;
 $('launch').disabled=true;button('launch','fork','推演中');txt('finding','正在推演两条历史…');
 const z=get(),cut=actionCell;
 const local=()=>{if(id!==requestID)return;
  try{acceptPair(key,[Branch.run(z,startState.w,null),Branch.run(z,startState.w,cut)])}
  catch(e){$('launch').disabled=false;button('launch','again','重试');txt('finding','本次计算未完成，请重试。')}
 };
 try{
  const u=URL.createObjectURL(new Blob([workerCode],{type:'text/javascript'}));
  worker=new Worker(u);URL.revokeObjectURL(u);
  worker.onmessage=e=>{if(requestID===id)acceptPair(key,e.data)};
  worker.onerror=e=>{e.preventDefault();if(requestID===id){worker?.terminate();worker=null;local()}};
  worker.postMessage({z,cut})
 }catch(e){setTimeout(local,45)}
}
bind('launch',launch);
bind('locate',()=>{pausePair();const z=get();point=(z.times[3]-z.times[1])/(z.end-z.times[1]);pairScene()});
function pairScene(){
 const z=get(),t=z.times[1]+Math.round(point*(z.end-z.times[1]));
 const counts=[];
 for(let k=0;k<2;k++){
  const side=paired[k],slots=side.initial.slice(),events=side.events.filter(e=>e.t<=t||e.k==='remove'),matches=events.filter(e=>e.match);
  for(const e of events){
   const i=slots.findIndex(q=>q.i===e.i);
   slots[i]={...slots[i],id:e.k==='birth'?e.id:0,r:e.r,g:e.g}
  }
  const marks=slots.filter(q=>q.id).map(q=>({id:q.id,key:flag(q.r,z),ring:matches.some(e=>e.id===q.id)}));
  const target=matches.find(e=>e.t===z.times[3]&&e.i===z.h[3].i);
  const edge=target&&t===target.t?[[target.parent,target.id]]:[];
  if(edge.length){const q=marks.find(m=>m.id===target.parent);if(q)q.ring=true}
  Optics.show($(k?'right':'left'),{type:'pair',slots,marks,cut:k?actionCell:undefined,arrows:edge});
  $(k?'statR':'statL').innerHTML='<span>新造同类乙</span><strong>'+matches.length+' 个</strong>';counts.push(matches)
 }
 txt('pairTime',tick(t)+' 轮');$('seekPair').value=Math.round(1000*point);$('seekPair').style.setProperty('--done',100*point+'%');
 const [a,b]=counts.map(s=>s.length),diff=a-b,final=point>=1;
 $('evidence').hidden=!final;$('pairEnd').hidden=final;
 if(t===z.times[3]){
  const found=counts.map(g=>g.find(e=>e.t===t&&e.i===z.h[3].i));
  txt('finding','第 '+tick(t)+' 轮，谁造出了新乙？');
  txt('explain','左边由新甲 '+found[0].parent+' 号组装。'+(found[1]?'右边由 '+found[1].parent+' 号组装。':'右边同一位置没有造出同类乙。')+' 圆圈标出这次组装的生产者和产物。')
 }else if(!final){
  txt('finding','两边同步推演');txt('explain','同一时间，两边可能已经有不同的生产者。计数保留了后来已经解体的乙。')
 }else{
  txt('finding',diff===0?'两边都造出了 '+a+' 个同类乙':(b?'移除后'+(diff>0?'少':'多')+'造了 '+Math.abs(diff)+' 个同类乙':'移除后，没有再造出同类乙'));
  const same=counts[0].find(q=>q.t===z.h[3].born),target=counts[1].find(q=>q.t===z.h[3].born&&q.i===z.h[3].i);
  let hint=target&&same?target.parent!==same.parent&&mode==='new'?'第 '+tick(same.t)+' 轮，原位置仍出现了同类乙。移除前由新甲组装，移除后换成了另一个部件。只看产物会漏掉这次变化。':'原记录中那一刻，同一位置仍出现了同类乙。':'原记录中，新甲在第 '+tick(z.h[3].born)+' 轮组装出乙。移除后，同一时刻、同一位置没有这个产物。';
  txt('explain',hint+' 这只是一次局部对照。')
 }
 pairButton()
}
function pairButton(){button('playPair',ptimer?'pause':point>=1?'again':'play',ptimer?'暂停':point>=1?'重播':'继续')}
function pausePair(){clearInterval(ptimer);ptimer=null;pairButton()}
function playPair(){
 if(ptimer){pausePair();return}if(!paired)return;if(point>=1)point=0;
 const t0=performance.now()-point*9200;
 ptimer=setInterval(()=>{point=Math.min(1,(performance.now()-t0)/9200);if(point>=1)pausePair();pairScene()},70);pairButton()
}
function endPair(){pausePair();point=1;pairScene()}
bind('pairEnd',endPair);bind('playPair',playPair);$('seekPair').oninput=e=>{pausePair();point=+e.target.value/1000;pairScene()};
bind('evidence',()=>{
 const z=get();
 modal('同类乙的组装记录','<p>位置用原世界的列、行表示。部件编号按各自世界的生成顺序分配，分叉后同号未必是同一部件。下表以位置与时间对照。</p>'+
 paired.map((r,k)=>'<h3>'+(k?'移除后':'自然演化')+'</h3>'+(r.events.filter(e=>e.match).map(e=>'<div class="log"><b>第 '+tick(e.t)+' 轮</b><span>'+e.parent+' 号造出 '+e.id+' 号</span><span>('+e.i%64+', '+(e.i>>6)+')</span></div>').join('')||'<p>未观察到同类乙。</p>')).join('')+'<p class="fine">移除时归还构成部件的两份材料。两边都通过四类材料和能量收支检查。</p>'+saveBtn());
 bind('saveFile',()=>download('yuan-branches-'+(which+1)+'-'+mode,{seed:archive.seed,case:which+1,start:z.times[1],end:z.end,baseline:paired[0],intervention:paired[1]}))
});
bind('compareHelp',()=>modal('怎样比较','<p>每个世界仍有 64 × 64 格，画面是以新甲为中心的 5 × 5 格。两边的能量、材料、规则、部件和随机数状态起初都相同。切换移除对象会从同一时刻重新开始。</p><p>右边只拆掉一次，其他规则照常执行。时间截至原记录中新乙解体的那一刻。青色和琥珀色分别代表与甲和乙即时功能相同的部件。只有材料类别也和旧乙一致的新产物才计数。</p><p>记录的是局部总产出，周围部件也能参与。数字相同不代表路径相同，数字减少也不能说明这个部件在所有环境中都不可缺少。</p>'));
function initWorld(){
 stopWorld();world=new C0.World(8,seed,true);selected=null;trace=[];recent=[];fast=1;txt('speed','1×');detector=new Detector(world.book);
 world.sinks=e=>{detector.tap(e);trace.push(e);if(e.k==='birth')recent.push(e)};
 renderWorld()
}
function rowLog(e){
 return '<div class="log"><span>'+tick(e.t,64)+' 轮</span><span>'+(e.k==='birth'?e.parent+' 号组装出 '+e.id+' 号':e.id+' 号'+(e.k==='remove'?'被移除':'解体'))+'</span></div>'
}
function renderWorld(){
 const slots=Array.from({length:64},(_,i)=>world.site(i)),active=slots.filter(q=>q.id);
 const {mass,E}=world.balance();
 txt('cultureStamp','已过 '+Math.floor(world.t/64)+' 轮');txt('seed','编号 '+seed+' ↗');
 txt('alive',world.count);txt('unique',new Set(active.map(q=>q.r)).size);txt('born',world.birth);txt('dead',world.death);
 txt('audit','材料总数 '+mass.reduce((a,b)=>a+b,0)+' · 当前能量 '+E+' · 手动移除 '+world.removed+' 次 · 收支平衡');
 const arrows=recent.filter(e=>world.id[e.i]===e.id&&world.id[e.from]===e.parent&&world.t-e.t<155).map(e=>[e.parent,e.id]);
 Optics.show($('cultureView'),{type:'dish',slots,focus:selected,arrows});
 const obj=world.book[selected];
 if(obj){
  $('current').innerHTML='<b>'+obj.id+' 号部件</b>　'+(obj.parent?'由 '+obj.parent+' 号组装':'初始放入')+'<div class="row"><button class="textlink" id="inside">查看规则 ↗</button><button class="textlink danger" id="remove">拆掉它</button><button id="deselect" class="textlink">取消选择</button></div>';
  bind('inside',()=>inspect(obj,true));bind('deselect',()=>{selected=null;renderWorld()});
  bind('remove',()=>{if(world.id[obj.i]===obj.id)world.disassemble(obj.i,true);selected=null;renderWorld()})
 }else $('current').innerHTML=world.count?'点选部件会暂停培养。<br>可以查看谁组装了它，也可以将它拆回材料。':'全部部件都已解体。没有生产者，剩余材料无法自行组装。';
 $('changes').innerHTML=trace.slice(-3).reverse().map(rowLog).join('')||'<p class="fine">运行后，这里会留下组装和解体记录。</p>';
 $('counts').innerHTML=[['功能返回',detector.returns],['接替候选',detector.swaps],['连续两轮',detector.chains]].map(([name,list])=>'<span>'+name+' <b>'+list.length+'</b></span>').join('');
 const ended=!world.count||world.t>=limit*64;
 if(ended)stopWorld();$('hundred').disabled=$('run').disabled=$('tick').disabled=ended;
 if(world.t>=limit*64)txt('current','已完成 '+limit+' 轮。可导出记录或从头开始。');
 updateWorld()
}
function updateWorld(){button('run',running?'pause':'play',running?'暂停':world?.t?'继续培养':'开始培养')}
function stopWorld(){running=false;clearInterval(clock);updateWorld()}
function advance(){
 selected=null;recent=recent.filter(e=>world.t-e.t<155);
 world.run(64);renderWorld()
}
function toggleWorld(){
 if(running){stopWorld();return}
 if(!world.count||world.t>=limit*64)return;
 selected=null;running=true;renderWorld();clock=setInterval(advance,245/fast);updateWorld()
}
function selectCell(id){stopWorld();selected=id;renderWorld()}
bind('hundred',()=>{stopWorld();selected=null;recent=[];world.run(Math.min(100*64,limit*64-world.t));recent=recent.filter(e=>world.t-e.t<155);renderWorld()});
bind('detect',()=>{
 const list=detector.chains.length?detector.chains:detector.swaps.length?detector.swaps:detector.returns;
 const ids=list.at(-1)||[];
 modal('追踪工作如何传下去','<h3>功能返回 · '+detector.returns.length+' 条</h3><p>甲造乙，乙又造出另一个甲。新旧甲能做的工作相同，和乙不同。</p><h3>接替候选 · '+detector.swaps.length+' 条</h3><p>新甲出现后，旧甲自然解体，新甲再造出与旧乙功能和材料类别都相同的乙。</p><h3>连续两轮 · '+detector.chains.length+' 条</h3><p>沿同一条组装链，再次满足上述过程。这里统计的是路径，可能共享部件。自由培养没有进一步排查材料来源和规则照搬，不能与三条历史记录直接比较。</p>'+
 (ids.length?'<h3>目前最长一类中的最近一条</h3>'+ids.map((id,j)=>'<button class="textlink" data-open="'+id+'">'+(j%2?'乙':'甲')+' · '+id+' 号</button>').join(' → ')+'<p>点击编号查看规则。已经解体的部件也可以查看。</p>':'<p>当前还没有观察到功能返回，可以继续推演。</p>'));
 many('[data-open]').forEach(b=>b.onclick=()=>inspect(world.book[+b.dataset.open],true))
});
bind('tick',()=>{stopWorld();advance()});bind('run',toggleWorld);
bind('speed',()=>{fast=fast===4?1:fast*2;txt('speed',fast+'×');if(running){stopWorld();toggleWorld()}});
bind('fresh',()=>{seed=1+Math.floor(Math.random()*99999998);initWorld()});
bind('reset',initWorld);
bind('seed',()=>{
 modal('按编号重建世界','<p>相同编号会生成相同起点和随机事件。每次手动拆解都可能改变后续历史。</p><div class="row"><input id="seedValue" aria-label="世界编号" type="number" inputmode="numeric" value="'+seed+'" min="1" max="99999999"><button class="filled" id="applySeed">重建</button></div><p id="seedError"></p>');
 bind('applySeed',()=>{let n=+$('seedValue').value;if(!Number.isInteger(n)||n<1||n>99999999)return txt('seedError','请输入 1 至 99999999 的整数');seed=n;initWorld();$('modal').close()})
});
$('cultureView').onclick=e=>{const q=Optics.hit($('cultureView'),e);if(q)selectCell(q.id)};
bind('pick',()=>{
 const ids=Array.from(world.id).filter(Boolean);
 modal('按编号选择','<p>每个数字代表当前仍在的一个部件。</p><div class="nodegrid">'+ids.map(i=>'<button data-q="'+i+'">'+i+'</button>').join('')+'</div>'+(ids.length?'':'部件已全部解体。'));
 many('[data-q]').forEach(b=>b.onclick=()=>{$('modal').close();selectCell(+b.dataset.q)})
});
bind('history',()=>{
 modal('培养记录','<p>世界编号 '+seed+'，每轮 64 次局部更新。下方按时间倒序列出最近 100 次变化。完整记录含初始部件、组合与拆解事件。</p>'+saveBtn()+'<h3>最近变化</h3>'+trace.slice(-100).reverse().map(rowLog).join(''));
 bind('saveFile',()=>download('yuan-culture-'+seed,{seed,size:8,t:world.t,ledger:world.balance(),observations:detector.results(),book:world.book,events:trace}))
});
document.addEventListener('visibilitychange',()=>{if(document.hidden)stop()});
document.addEventListener('keydown',e=>{
 if($('modal').open||e.target.matches('button,select,input,a'))return;
 if(e.code==='Space'){e.preventDefault();if(page==='observe')$('play').click();if(page==='culture')$('run').click();if(page==='compare'&&paired)playPair()}
 if(page==='observe'&&e.code==='ArrowRight')seek(pos+1);
 if(page==='observe'&&e.code==='ArrowLeft')seek(pos-1)
});
go();
