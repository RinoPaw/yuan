const variants={
 frozen:['记不住味道','右边每次都按出生时的偏好来选，吃过苦也不会改变。'],
 silent:['尝不到味道','右边的偏好会变，但它尝不出好坏，收不到味道反馈。'],
 neutral:['清空出生偏好','右边保留同样的学习规则，对每种藻都从 50% 的取食率开始。'],
 reverse:['第 13 次换食谱','两边都能记住味道。第 13 次起，右边的营养藻和苦藻互换。']
};
const right=(rows,n=lifeStep)=>rows.slice(0,n).filter(r=>r.ok).length;
function buildLife(){
 let pl=world.tapes[Math.floor(recipe/2)],food=world.maps[recipe],g=gene();
 A=simulate(g,pl,food,'live');B=simulate(g,pl,food,scenario);
 many('[data-case]').forEach(b=>b.setAttribute('aria-pressed',b.dataset.case===scenario));
 text('which',modes[kind]+' · 第 '+gen+' 代 '+num(idx+1)+' 号 · 食谱 '+(recipe+1)+' / 6');
 $('age').value=gen;
 text('rolea',gen?'正常学习':'初代个体');text('roleb',variants[scenario][0]);
 text('whycase',variants[scenario][1]);
 drawLife(false)
}
function drawLife(motionStep){
 lifeStart=motionStep&&moving?clock:-1;
 let n=lifeStep,a=A[n-1],b=B[n-1],name=algaeNames[a.i];
 const counts=[right(A),right(B)];
 [a,b].forEach((r,j)=>{
  let z=j?'b':'a',v=sig(r.after);
  text('points'+z,'选对 '+counts[j]+' / '+n+' 次');
  let event=r.eat?(r.reward>0?'吃下 · 有营养':'吃下 · 苦味'):'放过 · '+(r.ok?'避开苦味':'错过营养');
  if(scenario==='silent'&&j&&r.eat)event='吃下 · 尝不出味道';
  text('answer'+z,(r.ok?'✓ ':'× ')+event);
  $('answer'+z).className='result '+(r.ok?'yes':'no');
  text('prob'+z,'吃'+name+'的概率　'+pct(r.prob)+' → '+pct(v));$('fill'+z).style.width=pct(v);
  pair[j].draw()
 });
 let info=gen===0&&scenario==='frozen'?'初代还记不住味道，两边会一直做出相同选择。可以切到第 60 代试试。':
 (a.eat?(a.reward>0?'左边尝到了营养。':'左边尝到了苦味。'):'左边没吃，得不到新味道。')+
 (a.eat===b.eat?'看看下次还愿不愿意吃。':'这一次，两边做了不同的选择。');
 if(scenario==='reverse'&&n>=13)info=b.eat?'右边的食谱已经反转。同一颗藻，味道变了。':'右边放过了它，这次没机会发现味道已经变了。';
 if(n===1&&scenario==='frozen'&&gen>0)info='两边遇到同样的藻，抽到同样的随机数。观察它们下次吃这种藻的概率。';
 if(n===24){
  let gap=counts[0]-counts[1];
  info='左边选对 '+counts[0]+' 次，右边 '+counts[1]+' 次。'+(!gap?'这次打平。':(gap>0?'左边':'右边')+'多选对 '+Math.abs(gap)+' 次。')+'这是一次经历。'
 }
 $('stepNote').innerHTML='<b>第 '+n+' 次 · '+name+'藻</b>'+info;
 if(motionStep)flash($('stepNote'));
 text('lifeCount',n+' / 24');range('lifeSlider',n);$('lastT').disabled=n===1;$('nextT').disabled=n===24;
 text('endLife',n===24?'回开头':'看结局');lifeActions()
}
function lifeActions(){btn('playLife',replay?'pause':'play',replay?'暂停':lifeStep===24?'重看一生':lifeStep===1?'播放一生':'继续播放')}
function stopLife(){clearInterval(replay);replay=null;lifeActions()}
function seek(n,animate=false){stopLife();lifeStep=n;drawLife(animate)}
$('age').innerHTML=Array.from({length:61},(_,i)=>'<option value="'+i+'">第 '+i+' 代</option>').join('');
$('age').onchange=e=>{stopLife();gen=+e.target.value;idx=0;lifeStep=1;buildLife()};
$('food').onclick=()=>{stopLife();recipe=(recipe+1)%6;lifeStep=1;buildLife();flash($('which'))};
many('[data-case]').forEach(b=>b.onclick=()=>{
 stopLife();scenario=b.dataset.case;
 if(scenario==='reverse'&&lifeStep<13)lifeStep=13;
 buildLife();flash($('whycase'))
});
$('lifeSlider').oninput=e=>seek(+e.target.value);
$('lastT').onclick=()=>seek(Math.max(1,lifeStep-1));$('nextT').onclick=()=>seek(Math.min(24,lifeStep+1),true);
$('endLife').onclick=()=>seek(lifeStep===24?1:24);
$('playLife').onclick=()=>{
 if(replay){stopLife();return}
 if(lifeStep===24)lifeStep=1;
 drawLife(true);
 replay=setInterval(()=>{lifeStep++;drawLife(true);if(lifeStep>=24)stopLife()},1520);lifeActions()
};
$('research').onclick=()=>go('study');
function dialog(title,content){
 pause();if(choice)finishTaste();
 text('dtitle',title);$('bodytext').innerHTML=content;$('manual').showModal();$('manual').scrollTop=0
}
$('close').onclick=()=>$('manual').close();
$('manual').onclick=e=>{if(e.target===$('manual')){let r=$('manual').getBoundingClientRect();if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom)$('manual').close()}};
$('help').onclick=()=>dialog('怎样观察这片潮池？',
 '<p>问题很简单。父母尝过的味道不会传给孩子，孩子能不能继承利用经验的能力？</p>'+
 '<h3>先尝三颗藻</h3><p>你可以自己选吃还是放过。藻的味道在这三次里不会变。这是体验环节，你的选择不会改变实验分数。</p>'+
 '<h3>再看 60 代演化</h3><p>点「演化 60 代」，约 14 秒就能看完。每代选出 8 份出生基因，再繁衍出新一代。也可以切换环境或随机选亲本。水里的位置只为方便观察，颜色按家族循环。</p>'+
 '<h3>跟着一只小浮游</h3><p>点选水中的个体，进入「一生对照」。两边遇到的藻顺序相同，取食时的抽签也一样。拖动进度条，观察同一种藻再次出现时，两边会怎样选择。</p>'+
 '<h3>用更多样本核对</h3><p>「实验记录」里有 24 组验证、方法与逐组数据。波纹按钮可以切换动态效果。</p><p class="fine">'+(OFFLINE?'离线观察':'Flask 本地实验')+' · 当前编号 '+world.seed+'</p>');
$('how').onclick=()=>dialog('正确率是怎么算的？','<p>吃下营养藻，或者避开苦藻，算一次正确。放过时，计分者知道它的味道，小浮游不知道。</p><p>每轮遇到四种藻各一次，六轮共 24 次。图里取这一代全部 40 只个体在六份食谱中的平均正确率。横轴从初代到第 60 代，虚线是初代的 50%。</p><p>每对食谱的味道正好相反。初代没有记忆，因此在一份食谱猜对的选择，在另一份里就会猜错。</p>');
$('family').onclick=()=>{
 let x=idx,route=[];
 for(let h=gen;h>=0;h--){let r=world.runs[kind][h];if(h===gen||h%10===0)route.push('第 '+h+' 代 '+num(x+1)+' 号');x=r.parents[x]}
 const g=gene();
 dialog('家谱与基因','<h3>初代家族 '+num(state().roots[idx]+1)+'</h3><p>'+route.reverse().join(' → ')+'</p><p>按亲本编号向前追溯，每十代显示一次。每一代的编号只代表它在当代的位置。</p><h3>出生权重</h3><p>'+algaeNames.map((n,j)=>n+' '+g[j].toFixed(3)).join('　')+'</p><h3>更新系数</h3><p>'+g.slice(4).map((v,j)=>'abcd'[j]+' = '+v.toFixed(3)).join('　')+'</p><p>具体更新公式在「实验记录」中。</p>')
};
function actionsLog(){
 const n=lifeStep,g=gene();
 let prob=(a,i)=>pct(sig(a[n-1].weights[i]));
 let html='<p>截至第 '+n+' 次相遇，下一回遇到它们时，两边愿意吃下的概率如下。</p><table><tr><th>藻类</th><th>左边</th><th>右边</th></tr>'+algaeNames.map((v,i)=>'<tr><td>'+v+'</td><td>'+prob(A,i)+'</td><td>'+prob(B,i)+'</td></tr>').join('')+'</table><h3>24 次相遇</h3><p>每格先左后右，✓ 表示选对，× 表示选错。点任意一格就能回看。</p><div class="moves">';
 let tick=r=>'<span class="'+(r.ok?'yes':'no')+'">'+(r.ok?'✓':'×')+'</span>';
 html+=A.map((a,j)=>'<button class="record '+(j+1===n?'current':'')+'" data-step="'+(j+1)+'" aria-label="第 '+(j+1)+' 次 '+algaeNames[a.i]+'">'+(j+1)+mark(a.i)+'<span>'+tick(a)+'　'+tick(B[j])+'</span></button>').join('')+'</div>';
 dialog('逐次记录与偏好',html);
 many('[data-step]').forEach(b=>b.onclick=()=>{$('manual').close();seek(+b.dataset.step)})
}
$('allMoves').onclick=actionsLog;
function study(){
 let u=STUDY.mean;
 $('bars').innerHTML=[['tides','正常学习'],['neutral','只保留学习规则'],['frozen','记不住味道'],['silent','尝不到味道']].map(([key,name])=>'<div class="stat"><span>'+name+'</span><b>'+pct(u[key])+'</b><div class="track"><div style="width:'+pct(u[key])+'"></div></div></div>').join('');
 $('evidence').innerHTML='能记住味道时，24 组都比记不住时选得准。再把出生偏好清零，只保留学习规则，仍能选对 <strong>'+pct(u.neutral)+'</strong>。这个追加实验说明，后代能利用自己尝到的味道。';
 $('flipText').innerHTML='在第 13 次相遇时把营养和苦味互换，全程正确率跌到 <strong>'+pct(u.reversal)+'</strong>。一只小浮游如果总避开过去的苦藻，就很难发现它已经变得有营养。';
 text('others','一直在固定食谱中繁衍，后代在熟悉的食谱中选对 '+pct(u.stable_home)+'，换成六种食谱一起测，平均只选对 '+pct(u.stable)+'。如果亲本全靠随机抽签，六种食谱上的平均正确率是 '+pct(u.drift)+'。');
 text('hand','另一个参照是人为写好的规则。出生权重全为 1，尝到味道后，当前权重加上 4 倍反馈，限制到 −5 至 5。这样也能达到 '+pct(u.hand)+'。正常演化只高约 '+((u.tides-u.hand)*100).toFixed(1)+' 个百分点。');
 text('stats','正常学习比记不住的对照平均高 '+(STUDY.gain*100).toFixed(1)+' 个百分点。以独立演化种子为单位，有放回重采样 10,000 次，95% 自助区间是 '+STUDY.interval.map(x=>(x*100).toFixed(1)).join(' 至 ')+' 个百分点。抹去出生偏好是追加探索，使用同一批种子。');
 text('labtip',OFFLINE?'离线版可以回看内置个体，使用 Flask 版可重新生成种群。':'当前编号 '+world.seed+'。输入 1 到 99999999 的整数，生成一个新种群。只影响本次观察，24 组验证不变。');
 $('reseed').hidden=OFFLINE
}
function revisit(which){
 gen=60;idx=recipe=0;kind='tides';scenario=which;lifeChosen=true;lifeStep=which==='reverse'?13:1;go('life')
}
$('jumpFreeze').onclick=()=>revisit('frozen');$('jumpFlip').onclick=()=>revisit('reverse');
