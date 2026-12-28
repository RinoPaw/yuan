from pathlib import Path
def change(file,items):
    path=Path(file)
    data=path.read_text()
    for old,new in items:
        assert data.count(old)==1,old
        data=data.replace(old,new)
    path.write_text(data)
change('ui.js',[
("const label=(t)=>'第 '+min(96,1+floor(t/600))+' 天',clock=t=>label(t)+' · '+format(t%600/10,1)+' 秒';","""// The simulation still advances one fixed step at a time, independent of rendering.
const DAY_TICKS=600, DAY_SECONDS=10, TICKS_PER_SECOND=DAY_TICKS/DAY_SECONDS;
const dayTick=t=>t>=96*DAY_TICKS?DAY_TICKS:t%DAY_TICKS;
const dayTime=t=>format(floor(dayTick(t)*10/TICKS_PER_SECOND)/10,1);
const label=t=>'第 '+min(96,1+floor(t/DAY_TICKS))+' 天',clock=t=>label(t)+' · '+dayTime(t)+' 秒';"""),
('format((g.t-m.at)/10,1)', 'format((g.t-m.at)/TICKS_PER_SECOND,1)'),
('floor(tt/600)','floor(tt/DAY_TICKS)'),
(" put('bar',Array.from"," $('weather').style.setProperty('--day-progress',(dayTick(tt)*100/DAY_TICKS)+'%');\n put('bar',Array.from"),
("format((g.t%600)/10,1)+' s'","'日内 '+dayTime(g.t)+' / '+DAY_SECONDS+' 秒'"),
('format((w.t-a.t)/10,1)','format((w.t-a.t)/TICKS_PER_SECOND,1)'),
('w.t===w.start*600','w.t===w.start*DAY_TICKS'),
('g.t/600,w.storm','g.t/DAY_TICKS,w.storm'),
(""" speed=n;put('speeds',[1,5,20,100].map(v=>'<button class="'+(v===n?'active':'')+'" data-speed="'+v+'">'+v+'×</button>').join(''))""",""" speed=n;
 put('speeds',[1,5,20,100].map(v=>{
  const pace=DAY_SECONDS/v+' 秒/天';
  return '<button class="'+(v===n?'active':'')+'" data-speed="'+v+'" aria-pressed="'+(v===n)+'" title="'+pace+'">'+v+'×</button>'
 }).join('')+'<span class="pace">'+DAY_SECONDS/speed+' 秒/天</span>')"""),
('每模拟 60 秒过一天，12 天一季。','默认 1× 时，现实 10 秒过一天，2 分钟过一季。天气栏下的绿条显示今天的进度。切换倍速只改变播放速度，日内时间和行动用时按 1× 显示。'),
('const dt=clamp(time-lastFrame,0,200);lastFrame=time;', 'const dt=clamp(time-lastFrame,0,1000);lastFrame=max(lastFrame,time);'),
('drawTime+=dt;acc+=dt*speed;','drawTime+=dt;acc+=dt*speed*TICKS_PER_SECOND;'),
('while(acc>=100&&!w.end){','while(acc>=1000&&!w.end){'),
('w.step(manual);acc-=100;', 'w.step(manual);acc-=1000;'),
])
change("ui.css",[
('#weather .sun{color:#ffcf72}',"""#weather .sun{color:#ffcf72}
#weather{overflow:hidden}
#weather::after{content:"";position:absolute;bottom:0;left:0;width:var(--day-progress,0%);height:3px;background:var(--accent)}
.speeds .pace{font-size:12px;white-space:nowrap;color:var(--accent);font-variant-numeric:tabular-nums;padding:0 7px}
@media(min-width:981px) and (max-width:1190px){.player .speeds button{padding:0 5px}.speeds .pace{padding:0 4px;font-size:11px}}
@media(max-width:370px){.player .speeds button{padding:0 4px}#weather>span:last-child{display:none}}""")
])
change('README.md',[
('2026-12-23 · 可视化原型 v1','2026-12-23 · 可视化原型 v1.1'),
('直接打开 Yuan-Valley.html 即可离线玩。','直接打开 Yuan-Valley.html 即可离线玩。点击「运行」，默认 1× 每 10 秒过一天，每 2 分钟过一季，全程 96 天约 16 分钟。5×、20×、100× 分别为 2、0.5、0.1 秒一天。日内时钟、行动时长和记忆时间均以 1× 为准。'),
('固定 0.1 秒一步，每天 600 步','固定 0.1 模拟秒一步，每天 600 步，1× 每现实秒执行 60 步'),
('30 秒等待、单动作最长移动 120 秒','30 模拟秒等待（1× 下 5 秒）、单动作最长移动 120 模拟秒（1× 下 20 秒）'),
('就地采食简化为连续五秒操作','就地采食简化为连续五模拟秒操作（1× 下约 0.83 秒）')
])
