let game,playing=false,speed=1,elapsed=0,prev=performance.now(),painted=-100,clock=0;
let deep=false,pointer=null,section=0,look=null,boost=false,task=0;
const STEP=10000/3,finished=()=>game.i===LENGTH,kPlayer=()=>game.human?game.teams.length-1:0;
const need=()=>game.human&&!finished()&&!game.next.plans.at(-1)&&pointer==null;
const active=()=>game.human?shown().person:shown().main;
const symbol=(n)=>`<svg class="${n}" aria-hidden="true"><use href="#${n}"/></svg>`;
const button=(op,label,big=false)=>`<button data-do="${op}" class="${big?'dark':''}">${label}</button>`;
const bolts=n=>symbol('bolt')+n;
function start(seed=1,mode=2,level=0,human=false){
 task++;playing=false;pointer=look=null;elapsed=0;boost=false;section=0;game=voyage(seed,mode,level,human);send(game);prev=performance.now();update()
}
function play(on){
 if(on&&look){look=null;brain()}
 playing=!!on&&!finished()&&!need()&&pointer==null;prev=performance.now();controls()
}
function controls(){
 $('go').textContent=pointer!=null?'回到当前':finished()?'查看结局':need()?'请选航线':playing?'Ⅱ　暂停':'▶  '+(game.i||elapsed?'继续':'启航');
 $('go').disabled=need();$('one').disabled=need()||finished()&&pointer==null;
 $('one').textContent=pointer!=null?'下一条':game.human?'到港':'下一航';
 $('pace').textContent=10/speed+' 秒/天';
 document.querySelectorAll('[data-rate]').forEach(b=>{b.classList.toggle('on',speed===+b.dataset.rate);b.setAttribute('aria-pressed',speed===+b.dataset.rate)});
 for(const key of ['auto','human']){
  const match=game.human===(key==='human');$(key).classList.toggle('on',match);$(key).setAttribute('aria-pressed',match)
 }
 document.body.classList.toggle('running',playing);
 $('live').textContent=pointer!=null?'回放':finished()?'已结束':need()?'等待选岛':playing?'航行中':!game.i&&!elapsed?'待启航':'已暂停';
}
function copyHUD(r){
 const s=r.frame,classic=game.classic,tag=s.region,k=kPlayer(),a=active();
 const actor=(recorded()?r.end:r.pre)[k],power=r.pre[k].power;
 $('level').textContent=levels[game.level]+' · '+modes[game.mode];
 $('mission').textContent=classic?'24 天收集 '+goals[game.mode]+' 点灯能':'每 8 天点亮一座灯塔';
 $('day').textContent='第 '+(floor(s.i/3)+1)+' 天 · '+labels[s.phase];
 $('tide').textContent=(classic?'':skies[s.sky]+'  ·  ')+(s.tide>0?'↗ ':'↘ ')+tideWord(s.tide);
 $('battery').hidden=classic;
 put('battery',bolts(power)+`<span class="cells">${Array.from({length:7},(_,i)=>'<i class="'+(i<power?'charged':'')+'"></i>').join('')}</span>`);
 $('battery').title='出航前电量，上限 7 格';
 put('lamps',regions.map((n,i)=>{
  const lit=actor.lit[i],lost=!classic&&!lit&&(tag>i||r.end&&s.i===LEG*(i+1)-1);
  const amount=classic?actor.sum:actor.lamps[i];
  const percent=100*clamp(amount/game.targets[i]);
  return `<div class="lampBox ${lit?'lit':lost?'out':tag===i?'here':''}">${symbol('lamp')}<div><b>${n}</b><small>${lit?'已点亮':lost?'未点亮':!classic&&tag<i?'第 '+(1+i*8)+' 天':fmt(amount)+' / '+game.targets[i]}</small><div><i style="width:${percent}%"></i></div></div></div>`
 }).join(''));
 const chosen=a?.j??-1;
 put('names',s.choices.map((c,j)=>`<div class="isle ${chosen===j?'on':''}" style="left:${pools[j].x/6}%;top:${(pools[j].y-48)/3.42}%">${c.name}</div>`).join(''));
 const mode=a?.boost||(!a&&boost);
 $('tip').textContent=pointer!=null?'回放 · '+how(a,s):finished()?'航程结束':a?(game.human?'你':'阿原')+' · '+how(a,s):'点选岛屿出航';
 $('tip').classList.toggle('boosted',!!mode);
 const canRest=!classic&&power<7&&(s.phase<2||s.choices.every(c=>fares(c)>power));
 const canBoost=s.choices.some(c=>fares(c)+2<=power);
 if(!canBoost)boost=false;
 put('manual',need()&&!classic?`<div class="group"><button data-switch="0" class="${boost?'':'on'}">普通</button><button data-switch="1" class="${boost?'on':''}" ${canBoost?'':'disabled'}>增幅 ×1.6</button></div><span>${boost?'多耗 2 格':'选岛出航'}</span><button data-sail="-1" ${canRest?'':'disabled'}>补电 +${min(3,7-power)}</button>`:'');
 $('manual').hidden=!(need()&&!classic);
 put('choices',s.choices.map((c,j)=>{
  const [t,h,q,d]=c.raw,flag=j===chosen,charge=fares(c)+(need()?boost?2:0:flag&&a?.boost?2:0);
  const limited=need()&&!classic&&charge>power;
  return `<button class="choice ${flag?'chosen':''}" data-sail="${j}" ${limited?'disabled':''}>
  <span><b>${c.name}</b><em>${flag?(a.boost?'增幅 ✓':'✓'):limited?'缺电':need()?'出航':'查看'}</em></span>
  <span><strong class="${h===1?'ruby':'sapphire'}"><i></i>${crystal(h)} × ${q+2}</strong><small>${classic?'阻力 '+(d+2):bolts(charge)}</small></span></button>`
 }).join(''));
 const prevRow=recorded()?r:game.logs.at(-1),f=prevRow?.receipts[k];
 $('note').textContent=need()?(f?'上航你 '+sign(f.delta)+'，阿原 '+sign(prevRow.receipts[0].delta)+'。':'点击岛屿，或先查看今日航线。'):
 !f?(classic?'每航去一座岛，收集晶石换灯能。':'一天三航，共用电量。采晶换灯能。'):
 '第 '+(prevRow.frame.i+1)+' 航　'+(f.j<0?'留港补电':prevRow.frame.choices[f.j].name+' '+sign(f.delta)+' 灯能')+(game.human?'　阿原 '+sign(prevRow.receipts[0].delta):'');
 $('schedule').textContent=classic?'候选得分 ›':'今日航线 ›';
 $('foot').textContent='海图 '+game.seed+'　·　共 24 天　·　每天 3 航';
}
function compare(r){
 const actors=recorded()?r.end:r.pre,n=recorded()?r.frame.i+1:r.frame.i;
 const list=actors.map((a,i)=>({...a,i})).sort((a,b)=>b.sum-a.sum);
 const high=max(10,...actors.map(x=>x.sum));
 $('title').textContent=game.human?'同图挑战 · 累计灯能':'船队对照 · 累计灯能';
 put('leaders',list.filter(x=>[0,1,6,7,8,10].includes(x.id)).map(x=>`<div class="rank" style="--c:${colors[x.id]}"><span><i></i>${methods[x.id]}</span><b>${fixed(x.sum)}</b></div>`).join(''));
 if(n<1){put('chart','');return}
 const path=(i)=>'0,70 '+game.teams[i].history.slice(0,n).map((x,j)=>[(j+1)*1000/72,70-65*x.total/high].join(',')).join(' ');
 put('chart',`<svg viewBox="0 0 1000 76" preserveAspectRatio="none" aria-label="各队累计灯能走势"><path d="M333 0V75 M667 0V75 M0 70H1000" stroke="#b6cfbe" stroke-dasharray="4 4"/>${list.filter(x=>[0,1,6,7,8,10].includes(x.id)).map(x=>`<polyline points="${path(x.i)}" fill="none" stroke="${colors[x.id]}" stroke-width="${x.id===0?3:1.6}" vector-effect="non-scaling-stroke"/>`).join('')}</svg>`)
}
function update(){
 const r=shown();
 copyHUD(r);brain();compare(r);controls();draw()
}
function draw(){
 const r=shown(),a=active(),f=recorded()?0:elapsed/STEP;
 const lamps=(recorded()?r.end:r.pre)[kPlayer()].lit;
 render(r.frame,clock,f,a?.j??-1,-1,lamps);
 if(!game.classic)weatherArt(r.frame,clock,f,a);
 $('progress').style.transform='scaleX('+(recorded()?1:(r.frame.phase+f)/3)+')'
}
function settle(){
 landTrip(game);elapsed=0;look=null;boost=false;
 if(finished()){playing=false;update();ending();return}
 send(game);if(game.human)playing=false;update()
}
function tick(t){
 const dt=clamp(t-prev,0,1000);prev=max(t,prev);
 if(playing){
  let remaining=elapsed+dt*speed;
  while(playing&&remaining>=STEP-1e-7){remaining-=STEP;settle()}
  if(playing)elapsed=max(0,remaining)
 }
 if(!document.hidden&&!$('dlg').open&&t-painted>=(playing?32:90)){clock+=min(140,t-painted);painted=t;draw()}
 requestAnimationFrame(tick)
}
function inspect(i){
 play(false);look=null;pointer=i>=game.i||i==null?null:max(i,0);update()
}
function step(){
 if(pointer!=null){inspect(pointer+1);return}
 if(!finished()&&!need()){play(false);settle()}
}
function skip(){
 if(game.i<36){
  play(false);while(game.i<36){landTrip(game);send(game)}
  pointer=look=null;elapsed=section=0;update()
 }else if(game.i===36){step();inspect(36);section=2;brain()}else inspect(36)
}
function sail(j){
 if(need()){
  if(!humanPlan(game,j,boost))return;
  boost=false;look=null;update();play(true);
 }else if(j>=0){
  play(false);look={j,boost:shown().main.options.filter(o=>o.j===j).sort((a,b)=>(b.total??-1e6)-(a.total??-1e6))[0].boost};
  section=0;brain();terms()
 }
}
map.onclick=e=>{
 const q=map.getBoundingClientRect(),x=(e.clientX-q.left)*600/q.width,y=(e.clientY-q.top)*342/q.height;
 const j=pools.findIndex(p=>abs(x-p.x)<90&&y>p.y-90&&y<p.y+44);if(j>=0)sail(j)
};
function ask(human){
 if(game.i===0&&!elapsed||finished()){start(game.seed,game.mode,game.level,human);return}
 modal('重新开局？','<p>会从第一天重新出发，本局记录将清空。</p><div class="actions">'+button('close','保留本局')+'<button id="confirm" class="dark">重新出发</button></div>');
 $('confirm').onclick=()=>{$('dlg').close();start(game.seed,game.mode,game.level,human)}
}
function bind(){
 for(const id of ['guide','settings','test','all','detail','log','schedule','probe','close'])$(id).onclick=()=>ops[id]();
 $('go').onclick=()=>pointer!=null?inspect(null):finished()?ending():play(!playing);
 $('reset').onclick=()=>ask(game.human);$('one').onclick=step;
 $('human').onclick=()=>{if(!game.human)ask(true)};$('auto').onclick=()=>{if(game.human)ask(false)};
 $('scrub').oninput=e=>inspect(+e.target.value-1);
 $('prev').onclick=()=>inspect(shown().frame.i-1);$('next').onclick=()=>inspect(shown().frame.i+1);$('backLive').onclick=()=>inspect(null);$('jump').onclick=skip;
 $('expand').onclick=()=>{play(false);document.body.classList.toggle('focus');const big=document.body.classList.contains('focus');$('expand').textContent=big?'×':'⛶';$('expand').setAttribute('aria-label',big?'还原面板':'放大决策面板');$('expand').title=big?'还原面板':'放大面板';document.querySelector('.mind').scrollIntoView({block:'nearest'})};
 document.addEventListener('click',e=>{
  const b=e.target.closest('[data-node],button');if(!b||b.disabled)return;
  const d=b.dataset;
  if(d.deep){deep=!deep;brain()}
  if(d.rate){speed=+d.rate;controls()}
  if(d.sail!=null)sail(+d.sail);
  if(d.switch!=null){boost=!!+d.switch;copyHUD(shown())}
  if(d.tab!=null){section=+d.tab;look=null;brain()}
  if(d.pick!=null){play(false);look=+d.pick===shown().main.j?null:{j:+d.pick,boost:!!+d.b};brain()}
  if(d.model)params(d.model);
  if(d.trial!=null)trial(+d.trial);
  if(d.hop!=null){$('dlg').close();inspect(+d.hop)}
  if(d.do||d.node)ops[d.do||d.node]()
 });
 document.addEventListener('visibilitychange',()=>{if(document.hidden)play(false)});
 document.addEventListener('keydown',e=>{
  if($('dlg').open||e.repeat||e.target.closest('input,select'))return;
  if(['1','2','3'].includes(e.key)&&need())sail(+e.key-1);
  if(e.code==='Space'&&!e.target.closest('button')){e.preventDefault();$('go').click()}
  if(e.key==='ArrowRight')step();
  if(e.key==='ArrowLeft')inspect(shown().frame.i-1);
  if(e.key==='Escape'&&document.body.classList.contains('focus'))$('expand').click()
 })
}

