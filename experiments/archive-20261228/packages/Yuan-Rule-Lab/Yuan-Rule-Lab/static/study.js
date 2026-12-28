'use strict';
const corpus=JSON.parse($('learnData').textContent);
const fmt=n=>n.toLocaleString('en-US'), PC=(a,b)=>(100*a/b).toFixed(1)+'%';
let pickInput=6,reverseOrder=false,learned=null,showAnswer=false,exam=0,scopeSet='unseen',fitState=0;
const readRule=(r,i)=>(r>>>(3*i))&7;
const printTable=(name,r,highlight=-1,cls='',compare=null)=>{
 let cells=Array.from({length:8},(_,i)=>'<b class="'+((Array.isArray(highlight)?highlight.includes(i):i===highlight)?'lit ':'')+(compare!==null&&readRule(r,i)!==readRule(compare,i)?'wrong':'')+'">'+(r===null?'·':readRule(r,i))+'</b>').join('');
 return '<div class="digits '+cls+'"><span>'+name+'</span>'+cells+'</div>'
};
function lesson(z,reset=true){
 if(reset)reverseOrder=false;
 const slots=[1,2,2,3,3],q=z.h[slots[pos]],a=z.parents[q.parent],b=z.parents[q.mate];
 const mateFirst=C0.combine(a.r,b.r)===q.r&&C0.pair(a.r,1)===q.g;
 const order=mateFirst!==reverseOrder?[b,a]:[a,b];
 const label=p=>p===b?'搭档':'组装者',color=p=>p===b?'blue':'mint';
 const t=pickInput,u=C0.read(order[0].r,t),v=C0.read(order[1].r,u);
 const out=C0.combine(order[1].r,order[0].r),delta=code(out).filter((n,i)=>n!==C0.read(q.r,i)).length;
 const caption=['新部件','新甲','新甲','新乙','新乙'][pos];
 const names=['新表怎样写出来？','新甲的表从哪来？','解体后谁还在工作？','新乙是谁造的？','新乙能接下去吗？'];
 txt('logicTitle',names[pos]);
 const flip='<button id="flip" class="textlink"><i>'+icon('shuffle')+'</i>'+(reverseOrder?'恢复原顺序':'交换顺序')+'</button>';
 const prompt=reverseOrder?('只交换两张表的顺序。'+(delta===0?'新表完全相同。':C0.role(q.r)===C0.role(out)?'新表有变化，但能做的工作相同。':'新部件能做的工作也变了。')):pos===2?'旧甲已经解体。下面是新甲出生时从旧乙和搭档那里得到的表。':pos===4?'回看新乙出生时用的规则。'+(z.links.length?'它后来组装了两个部件，功能都不像甲。':'它解体前没有再组装新部件。'):'点一个输入，看它经过两次查表，写进'+caption+'的对应位置。';
 $('fig').innerHTML='<p class="context">'+prompt+'</p><div class="calc"><div class="digits inputs"><span>输入</span>'+code(q.r).map((_,i)=>'<button data-digit="'+i+'" aria-pressed="'+(t===i)+'">'+i+'</button>').join('')+'</div>'+
 printTable(label(order[0]),order[0].r,t,color(order[0]))+printTable(label(order[1]),order[1].r,u,color(order[1]))+
 printTable(reverseOrder?'假设结果':caption,out,t,'gold',reverseOrder?q.r:null)+'</div>'+
 '<div class="signal"><span>输入<strong>'+t+'</strong></span><i>'+icon('arr')+'</i><span class="'+color(order[0])+'">'+label(order[0])+'查得<strong>'+u+'</strong></span><i>'+icon('arr')+'</i><span class="'+color(order[1])+'">'+label(order[1])+'查得<strong>'+v+'</strong></span></div>'+
 '<div class="row explain"><span>'+(reverseOrder?'模拟换序，'+delta+' 格变化':'新表第 '+t+' 号格写入 '+v)+'</span>'+flip+'</div>';
 const update=()=>{pauseObs();lesson(z,false)};
 many('[data-digit]').forEach(btn=>btn.onclick=()=>{pickInput=+btn.dataset.digit;update();$('fig').querySelector('[aria-pressed=true]').focus({preventScroll:true})});
 bind('flip',()=>{reverseOrder=!reverseOrder;update()});
 bind('orderHelp',()=>modal('数字如何变成一条规则？','<h3>先看一格</h3><p>每个部件都带着一张表。上排从 0 到 7 是格子的编号，下面的数字是取出的值。第一次查出 '+u+' 后，第二张表就要去查 '+u+' 号格。做完 8 次，新部件就有了自己的表。</p><h3>这张表能做什么？</h3><p>它决定部件能帮邻格激活哪种材料，也决定下次制造部件时需要哪两份材料。每个数字除以 4，余数从 0 到 3 分别对应材料 1 到 4。</p><h3>顺序谁来决定？</h3><p>模拟器随机选用组装者表中的一对格子。若用 1、2 号格，就先查搭档、再查组装者。若用 3、4 号格，顺序相反。没有搭档则照抄本表。本次组装实际先查'+(mateFirst?'搭档':'组装者')+'。交换顺序只做假设演算，不修改真实历史。</p><p>「学习规则」里的程序不知道这条选择规则，只拿到两个部件的表、用料和组装结果，尝试反推规律。</p>'))
}
// The learner sees lookup operations, material matches and training records.
// It cannot call the C0 simulator or read the held-out data.
function pathRule(a,b,s){
 let r=0;for(let k=0;k<8;k++){
  let n=k;for(const ch of s)n=readRule(ch==='A'?a:b,n);
  r|=n<<(k*3)
 }return r
}
function accept(a,b,g,i,j){
 function match(k,m){return !k||readRule(k<=8?a:b,(k-1)%8)%4===m}
 return match(i,g>>2)&&match(j,g&3)
}
function search(records,paths){
 const n=paths.length;
 const tests=[];
 for(let i=0;i<17;i++)for(let j=0;j<17;j++)tests.push([i,j]);
 tests.sort((a,b)=>+!!a[0]+ +!!a[1]- +!!b[0]- +!!b[1]);
 let counts=new Uint32Array(n),hits=tests.map(()=>new Uint32Array(n));
 for(const [a,b,g,target,w] of records){
  const exact=[];
  for(let k=0;k<n;k++)if(pathRule(a,b,paths[k])===target){counts[k]+=w;exact.push(k)}
  for(let t=0;t<tests.length;t++){
   const [i,j]=tests[t];
   if(accept(a,b,g,i,j))for(const k of exact)hits[t][k]+=w
  }
 }
 let best=-1,model=null;
 for(let t=0;t<tests.length;t++){
  const ok=hits[t],no=counts.map((s,k)=>s-ok[k]);
  const hit=ok.indexOf(Math.max(...ok)),miss=no.indexOf(Math.max(...no));
  if(ok[hit]+no[miss]>best){best=ok[hit]+no[miss];model={cond:tests[t],hit,miss,constant:counts.indexOf(Math.max(...counts)),best}}
 }
 return model
}
function infer(model,[seed,id,a,b,g]){
 let check=accept(a,b,g,...model.cond),rule=corpus.programs[check?model.hit:model.miss];
 return {word:pathRule(a,b,rule),check,rule}
}
const renderPath=path=>Array.from(path,k=>k==='A'?'组装者':'搭档').join(' → ')||'原样输出';
const descSlot=k=>k<=8?'组装者 '+(k-1):'搭档 '+(k-9);
function renderTraining(){
 const box=$('searchFlow');
 if(!learned){
  box.innerHTML='<div class="studyFlow">'+[
  ['读样本','32 个模拟世界，'+fmt(corpus.train.n)+' 条双人组装记录。'],
  ['试顺序','允许查表 0 至 3 次。先找出能解释最多记录的固定顺序。'],
  ['加判断','用两种材料做线索，试着在不同条件下改用不同的查表顺序。']
  ].map(([n,p],i)=>'<div><em>'+num(i+1)+'</em><span><b>'+n+'</b><small>'+p+'</small></span></div>').join('')+'</div>';
  return
 }
 const m=learned,pa=corpus.programs;
 const prompt=m.cond[0]&&m.cond[1]?'材料是否与'+descSlot(m.cond[0])+'、'+(m.cond[1]-1)+' 号格对应？':'检查材料是否匹配';
 box.innerHTML='<div class="tree"><span>从训练数据学到的条件</span><strong>'+prompt+'</strong><svg viewBox="0 0 300 26" aria-hidden="true"><path d="M150 0V12H62V26M150 12H238V26" fill="none" stroke="#7092af" stroke-width="1.7"/></svg><div class="leaves"><div><span>匹配</span><b>'+renderPath(pa[m.hit])+'</b></div><div><span>不匹配</span><b>'+renderPath(pa[m.miss])+'</b></div></div></div>'+
 '<p class="context">固定用「'+renderPath(pa[m.constant])+'」能解释 '+fmt(corpus.train.fixed.exact)+' 条。加上这个判断后，能解释 '+fmt(m.best)+' 条。</p>';
 button('fit','again','重新学习');txt('fitMsg','训练集整表命中 '+PC(m.best,corpus.train.n))
}
function fit(){
 if(fitState)return;
 fitState=1;showAnswer=false;$('fit').disabled=true;txt('fitMsg','逐条核对训练记录…');
 requestAnimationFrame(()=>setTimeout(()=>{
  const m=search(corpus.rows,corpus.programs);
  const good=corpus.questions.filter(q=>infer(m,q).word===q[5]).length;
  if(m.best!==corpus.train.search.exact||good!==corpus.unseen.search.exact){txt('fitMsg','校验失败，请重新载入');fitState=0;$('fit').disabled=false;return}
  learned=m;fitState=0;$('fit').disabled=false;renderTraining();question();
  if(!still)$('searchFlow').animate([{opacity:.2,transform:'translateY(6px)'},{opacity:1,transform:'translateY(0)'}],{duration:400})
 },40))
}
function question(){
 const q=corpus.questions[exam],[seed,id,a,b,g,trueR,net,gate]=q;
 const pred=learned?infer(learned,q):null,open=showAnswer&&learned,ok=pred?.word===trueR;
 const actual=readRule(a,3)%4===(g>>2)&&readRule(a,4)%4===(g&3);
 const ambiguity=accept(a,b,g,2,3)&&accept(a,b,g,4,5);
 const mat=n=>n%4+1;
 let reason=pred?'组装者的 3、4 号格对应材料 '+mat(readRule(a,3))+' 和 '+mat(readRule(a,4))+'，与本题用料'+(actual?'一致':'不同')+'。':'程序学完后，先看预测，再和模拟器留下的真实结果逐格对照。';
 if(open&&!ok&&ambiguity)reason='1、2 号格和 3、4 号格都对应材料 '+(1+(g>>2))+' 和 '+(1+(g&3))+'。两种顺序用料相同，记录没有留下随机选择的结果。程序这次选错了。';
 $('challenge').innerHTML='<div class="questionrow"><span>测试 '+(exam+1)+' / '+corpus.questions.length+'</span><span>用料 <strong>'+(1+(g>>2))+' ＋ '+(1+(g&3))+'</strong></span></div><div class="calc">'+
 '<div class="digits ruler"><span>格号</span>'+Array.from({length:8},(_,i)=>'<b>'+i+'</b>').join('')+'</div>'+printTable('组装者',a,pred?(open&&!ok&&ambiguity?[1,2,3,4]:[3,4]):-1,'mint')+printTable('搭档',b,-1,'blue')+printTable('预测表',pred?pred.word:null,-1,'gold',open?trueR:null)+printTable('真实表',open?trueR:null,-1,'mint')+
 '</div><p class="verdict">'+(pred?renderPath(pred.rule):'预测表待生成')+(open?(ok?' · 全部正确':' · 有差异'):'')+'</p><p class="context">'+reason+'</p>';
 $('answer').disabled=!learned;txt('answer',open?'下一条':'揭晓新表');
 $('mistakes').disabled=!learned
}
function scores(){
 const s=corpus[scopeSet];
 $('unseenBtn').setAttribute('aria-pressed',scopeSet==='unseen');$('allBtn').setAttribute('aria-pressed',scopeSet==='test');
 $('scoreBody').innerHTML='<p class="context">'+(scopeSet==='unseen'?'这 642 次组装使用的两张表从未在训练集或验证集中搭配过，交换位置也排除。':'这里包含 16 个留出世界的全部双人组装，部分配对在训练时见过。')+'统计单位是组装事件，八格全部正确才计一次。</p>'+
 [['search','搜索查表程序'],['gate','网络选顺序'],['fixed','固定查表顺序'],['neural','网络直接填表']].map(([k,n])=>'<div class="barscore '+k+'"><span>'+n+'</span><div><i style="width:'+PC(s[k].exact,s.n)+'"></i></div><small>'+fmt(s[k].exact)+' / '+fmt(s.n)+'</small><b>'+PC(s[k].exact,s.n)+'</b></div>').join('')+
 '<p class="takeaway">程序搜索答对 '+fmt(s.search.exact)+' 条，能查表的网络答对 '+fmt(s.gate.exact)+' 条，只差两条。让网络直接填表时，它还得自己学会查表。所有世界都使用相同的组装规则。</p>'
}
function method(){
 modal('怎么测，怎样复算？','<h3>谁在学习？</h3><p>这里有两层程序。里层是人工生命模拟器，按给定的局部规则组装和拆解部件。外层是学习程序，从这些部件留下的记录反推组装规律。学习结果不写回模拟世界。</p><h3>先分世界，再看结果</h3><p>56 个 16 × 16 世界各运行 512 轮，仅保留有搭档的组装。32 个用于训练，8 个用于选择网络训练轮次，最后 16 个只做测试。输入为两张表和已经选定的材料组合，隐藏随机选择和新表。</p><p>测试中的 6,512 次组装里，642 次来自训练和验证均未出现的 485 种无序配对。这里的配对是两张规则表的组合，不要求单张表也全新。这些事件有重复和共同前史。</p><h3>四种方法</h3><p>① 搜索一个根据材料选择查表顺序的小程序。② 给神经网络两条查表路径和材料匹配特征，让它选路径。③ 永远使用训练时最好的固定顺序。④ 把表和材料做独热编码，交给两层隐藏层的神经网络直接预测八格。</p><p>查表操作和材料匹配是人给的先验。搜索器和选顺序的网络都有这个便利。页面能重新运行搜索，网络成绩来自离线训练。只验证了同一种物理规则下的新配对，没有证明跨世界学习或自我维持。</p>'+saveBtn('导出测试明细'));
 bind('saveFile',()=>download('yuan-lookup',{scores:corpus.unseen,model:learned||corpus.models,unseen:corpus.questions.map(q=>({seed:q[0],id:q[1],maker:code(q[2]),partner:code(q[3]),materials:[1+(q[4]>>2),1+(q[4]&3)],observed:code(q[5]),direct:code(q[6]),gate:code(q[7]),search:code(infer(learned||corpus.models,q).word)}))}))
}
function labLearn(){renderTraining();question();scores()}
bind('fit',fit);bind('swapQ',()=>{exam=(exam+1)%corpus.questions.length;showAnswer=false;question()});
bind('answer',()=>{if(showAnswer){$('swapQ').click();return}showAnswer=true;question()});
bind('mistakes',()=>{if(!learned)return;for(let i=1;i<=corpus.questions.length;i++){
 let q=(exam+i)%corpus.questions.length;if(infer(learned,corpus.questions[q]).word!==corpus.questions[q][5]){exam=q;showAnswer=true;question();break}
}});
bind('method',method);
bind('allBtn',()=>{scopeSet='test';scores()});
bind('unseenBtn',()=>{scopeSet='unseen';scores()});
bind('algo',()=>modal('程序怎么学会判断？','<h3>找查表路径</h3><p>一次可以查组装者或搭档的表。最多查三次，加上不查的情况，共有 15 条候选路径。把每条路径用在 8 个输入上，只有整张表都对，才算解释了这条样本。</p><h3>再找选择条件</h3><p>表格从 0 号开始。格内数字 0 或 4 都对应材料 1，1 或 5 对应材料 2，2 或 6 对应材料 3，3 或 7 对应材料 4。程序分别检查活化材料和普通材料是否匹配。</p><p>两种用料各能与 16 个位置之一比较，也可以不比。共 17 × 17 种条件。每个条件的两边分别选最准确的路径，等价于比较 65,025 个候选程序。</p><p>训练只读 13,479 条历史输入和正确输出，不读模拟器当时的随机选择。相同记录在页面中合并并按频次计分。最后用留出的新组合复算。</p>'));
bind('results',()=>{if(location.hash!=='#learn')history.pushState(null,'','#learn');go();document.querySelector('.scorepanel').scrollIntoView({block:'start',behavior:'instant'})});
go();
