from pathlib import Path
import csv
base=Path(__file__).resolve().parent
f=base/'autonomy_summary.csv'
r={(s['test'],s['bath'],s['arm'],s['lag'],s['metric']):tuple(float(s[k]) for k in ['mean','lo','hi']) for s in csv.DictReader(f.open())}
times=(0,512,2048,8192,32768,65536)
def A(bath,arm,u,metric):
    return r['A',str(bath),str(arm),str(u),metric][0]
def graphic(bath):
    series=[('宽口径，含被动激活','#006960','surv'),('只计燃料激活','#b04b2b','surv_fuel')]
    html='<div class="'+('driveonly' if bath==1 else 'eqonly')+'"><figure><figcaption>仍有接力的起点占比　'+('燃料驱动' if bath==1 else '平衡外浴')+'</figcaption>'
    svg='<svg viewBox="0 0 680 270" role="img" aria-label="宽窄两种接力的留存率"><g font-family="sans-serif" font-size="15" fill="#40575b">'
    for scale in [0,25,50,75,100]:
        y=208-1.75*scale
        svg+=f'<text x="52" y="{y+5}" text-anchor="end">{scale}%</text><path d="M65 {y} H628" stroke="#dce5e4"/>'
    for j,u in enumerate(times):
        svg+=f'<text x="{70+j*110}" y="232" text-anchor="middle">{u:,}</text>'
    for n,(label,color,key) in enumerate(series):
        p=[(70+j*110,208-175*A(bath,0,u,key)) for j,u in enumerate(times)]
        svg+='<polyline points="'+' '.join(f'{x},{y:.2f}' for x,y in p)+f'" fill="none" stroke="{color}" stroke-width="3" '+('stroke-dasharray="6 4"' if n else '')+'/>'
        for j,(x,y) in enumerate(p):
            svg+=f'<circle cx="{x}" cy="{y}" r="{5-n*2}" fill="{color}"><title>{label}　{times[j]} 步　{A(bath,0,times[j],key):.2%}</title></circle>'
        svg+=f'<text x="{99+275*n}" y="262" fill="{color}">{"┄" if n else "━"} {label}</text>'
    html+=svg+'</g></svg><table><tr><th>步数</th><th>平均活跃数</th><th>宽口径起点</th><th>仅燃料起点</th></tr>'
    for u in times:
        html+=f'<tr><td>{u:,}</td><td>{A(bath,0,u,"A"):.2f}</td><td>{round(A(bath,0,u,"surv")*576)}/576</td><td>{round(A(bath,0,u,"surv_fuel")*576)}/576</td></tr>'
    return html+'</table></figure></div>'
damage=''
for k,txt in enumerate(['不清除','清除中央','清除全场','清除全场再关边界']):
    damage+=f'<tr><td>{txt}</td><td>{A(1,k,32768,"A"):.2f}</td><td>{A(1,k,32768,"central"):.2f}</td><td>{A(1,k,65536,"net_flux_2"):.2f}</td></tr>'
btable=''
for key,desc in [('direct','眼前接力'),('op','再造机会（主结果）'),('exact','精确同型再现'),('done','新机会得到使用'),('fresh','由新进入材料承担'),('tagged','沿原 B 接力路径再现'),('after_exit','B 离开后再现')]:
    closed,opened,gap=[r['B','1',arm,'32768',key] for arm in ['0','1','1-0']]
    btable+=f'<tr><td>{desc}</td><td>{closed[0]:.2%}</td><td>{opened[0]:.2%}</td><td>{100*gap[0]:+.2f} [{100*gap[1]:+.2f}, {100*gap[2]:+.2f}]</td></tr>'
html=(base/'autonomy_template.txt').read_text(encoding='utf-8-sig').replace('@@damage@@',damage).replace('@@btable@@',btable).replace('@@curves@@',graphic(1)+graphic(3))
assert '@@' not in html
(base/'yuan-autonomy-20261212.html').write_text(html,encoding='utf-8')

