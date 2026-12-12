"""Standalone descriptive time course and Q/R effect estimates."""
from analyze import root,csv
def table(name):
    with (root/(name+'.csv')).open(encoding='utf8') as f:return list(csv.DictReader(f))
s={(x['metric'],x['bath']):x for x in table('resource_summary')}
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="520" viewBox="0 0 960 520" role="img"><title>人工改善局部布局后，接替概率变化</title><rect width="960" height="520" rx="14" fill="#F5F7F4"/><g font-family="Microsoft YaHei, Noto Sans CJK SC, sans-serif" fill="#163940" font-size="15">']
def label(x,y,t,size=15,col='#163940',style='start',weight=400):
    svg.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{col}" text-anchor="{style}" font-weight="{weight}">{t}</text>')
def line(x,y,u,v,col='#CDD9D4',w=1):
    svg.append(f'<path d="M{x} {y} L{u} {v}" stroke="{col}" stroke-width="{w}"/>')
label(32,44,'把资源挪到有利位置后，接手能快多少？',26,weight=700)
label(32,75,'驱动环境 · 有改善机会的 793 个局面 · 差值为人工改善减原布局，单位为百分点')
for x,t in [(32,'Q　首次接手的累计概率差'),(520,'R　用新随机流追踪资源去向')]:label(x,123,t,19,weight=700)
teal='#006D61';rust='#AA4F1B'
for a in range(0,13,3):
    y=386-18*a
    line(65,y,465,y);label(53,y+5,str(a),14,style='end')
points=[]
for i,r in enumerate(x for x in table('timing') if x['bath']=='1' and x['mode']=='K' and x['swap']=='best' and x['time']!='wait'):
    x=80+61*i
    y,lo,hi=[386-1800*float(r[k]) for k in ['effect','lo','hi']]
    if points:line(*points[-1],x,y,teal,2.6)
    points.append((x,y));line(x,lo,x,hi,teal,2)
    for v in [lo,hi]:line(x-5,v,x+5,v,teal,2)
    svg.append(f'<circle cx="{x}" cy="{y}" r="5" fill="{teal}"/>')
    label(x,hi-10,f'{100*float(r["effect"]):.2f}',14,teal,'middle',600)
    label(x,410,r['time'],13,style='middle')
label(255,439,'观察步数 · 每格时间翻倍',14,style='middle')
for n in [0,3,6,9]:
    xx=697+18.5*n;line(xx,154,xx,388);label(xx,410,str(n),14,style='middle')
for i,(k,t) in enumerate([('early','前 256 步 · 全部'),('earlyTag','前 256 步 · 挪动资源'),('tag','257–1,024 · 挪动资源'),('other','257–1,024 · 其他资源'),('late','1,025–2,048 · 其他资源')]):
    row=s['on_'+k,'1'];v,lo,hi=[100*float(row[q]) for q in ['mean','lo','hi']]
    col=rust if i>=3 else teal
    y=177+i*47;label(514,y+5,t,14)
    line(697+18.5*lo,y,697+18.5*hi,y,col,3)
    svg.append(f'<circle cx="{697+18.5*v}" cy="{y}" r="5" fill="{col}"/>')
    label(697+18.5*hi+8,y+5,f'{v:+.2f}',14,col,weight=600)
label(32,477,'线段表示按世界配对的名义 95% 区间。左图为事后分窗，右图复用局面，每个局面用 32 条新流。',14)
label(32,500,'同一条轨迹可能用到两类资源，分组概率不能相加。对照布局由实验者选择。',14)
svg.append('</g></svg>')
(root/'timing.svg').write_text(''.join(svg),encoding='utf8')
