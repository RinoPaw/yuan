from orgstage_stats import read, base
from html.parser import HTMLParser
from pathlib import Path
def f(x,n=3):
    return f'{x:+.{n}f}'.replace('-','−')
M={}
for key in ['g','g2']:
    for r in read(key+'summary'):
        if r['lag']=='32768' and r['layer']=='all':
            M[key,int(r['bath']),r['metric'],r['share']]=tuple(float(r[c]) for c in ('mean','lo','hi'))
def val(m,k='g2',b=1,s='delta',scale=100):
    return tuple(i*scale for i in M[k,b,m,s])
def plot():
    rows=[('首次 · 再共享','renew','g'),('复测 · 再共享','renew','g2'),('复测 · 8,192 步后才开始','deferred','g2'),('复测 · 原供者已离开','after_exit','g2'),('复测 · 离开且双重更替','joint','g2')]
    a=['<figure><div class="plot"><div class="spacer"></div><div class="axis"><span>−1</span><span>0</span><span>+1</span></div><div class="spacer"></div>']
    for name,m,k in rows:
        v,l,h=val(m,k)
        assert -1<l<=v<=h<1
        cls='weak' if l<=0<=h else ''
        a.append(f'<span>{name}</span><span class="v">{f(v)}　[{f(l)}, {f(h)}]</span><span class="track {cls}"><span class="ci" style="left:{(l+1)*50:.4f}%;width:{(h-l)*50:.4f}%"></span><span class="dot" style="left:{(v+1)*50:.4f}%"></span></span>')
    return ''.join(a)+'</div><figcaption>双重更替要求原供者已经离开，后续供者和资源都在干预之后进入。最后三行是分别计算的辅助指标。延后指标按逆反应开始时间划分。</figcaption></figure>'
def table(head,rows):
    return '<div class="wrap"><table><thead><tr>'+''.join(f'<th>{x}</th>' for x in head)+'</tr></thead><tbody>'+''.join(('<tr class="main">' if main else '<tr>')+''.join(f'<td>{v}</td>' for v in values)+'</tr>' for main,values in rows)+'</tbody></table></div>'
def renew():
    rows=[]
    for title,k,b,m in [('其他材料先用 · G2','g2',1,'other'),('再次共享 · G','g',1,'renew'),('再次共享 · G2','g2',1,'renew'),('平衡组再次共享 · G2','g2',3,'renew'),('双重更替 · G2','g2',1,'joint')]:
        v,l,h=val(m,k,b)
        rows.append((title=='再次共享 · G2',[title,*[f'{val(m,k,b,s)[0]:.2f}%' for s in '01'],f(v),f'[{f(l)}, {f(h)}]']))
    return table(['测量项目','暂时独享','保留共享','差值（百分点）','95% 区间'],rows)
def net():
    rows=[]
    for title,m,b in [('前 2,048 步','early',1),('之后至 32,768 步','late',1),('全窗合计','net',1),('其中，最初那份燃料','tagged_net',1),('其余资源合计','rest_net',1),('平衡组全窗合计','net',3)]:
        v,l,h=val(m,'g2',b,scale=1)
        rows.append((m=='net' and b==1,[title,f(v),f'[{f(l)}, {f(h)}]']))
    return table(['G2 · 复测','净转换差（次）','95% 区间'],rows)
def boards():
    r,=read('h_origin')
    state=list(r['state'])
    assert len(state)==64 and all(state[i] in '9a' for i in [38,45,47,54]) and state[46]=='9' and state[54]=='a'
    a=[]
    for idx in (1,2):
        if idx==2:state[46],state[54]=state[54],state[46]
        a.append(f'<div class="board board{idx}" role="img" aria-label="第{idx}种布局，红框为第46与54格">')
        for i,z in enumerate(state):
            sym='·PPPPAAAAFW'[int(z,16)]
            cls='empty' if z=='0' else 'c'+sym
            if i in (46,54):cls+=' picked'
            a.append(f'<span class="cell {cls}" title="第 {i} 格 · {sym}">{sym}</span>')
        a.append('</div>')
    return ''.join(a)
html=''.join((base/f'orgstage_{key}.html').read_text(encoding='utf-8-sig') for key in ['top','bottom'])
for name,v in [('GIT','https://github.com/RinoPaw/yuan/blob/4c00ad3e8709dca2c1d436361694a4982b41c8a4/'),('PLOT',plot()),('RENEW',renew()),('NET',net()),('BOARDS',boards())]:
    html=html.replace('{{'+name+'}}',v)
assert '{{' not in html and '�' not in html
class Check(HTMLParser):
    track=[];anchors=set();refs=[];cells=0
    def handle_starttag(self,tag,attrs):
        if tag not in ('br','input','meta'):self.track.append(tag)
        d=dict(attrs)
        if 'id' in d:
            assert d['id'] not in self.anchors
            self.anchors.add(d['id'])
        if d.get('href','').startswith('#'):self.refs.append(d['href'][1:])
        if d.get('class','').startswith('cell '):self.cells+=1
    def handle_endtag(self,tag):assert tag==self.track.pop(),tag
c=Check()
c.feed(html);c.close()
assert not c.track and set(c.refs)<=c.anchors and c.cells==128
assert '−0.154, +0.356' in html and '93.30%' in html
out=base/'yuan-organization-map-20261212.html'
out.write_text(html,encoding='utf8')
print('PASS HTML',len(html),c.cells,'cells',len(c.refs),'internal links')

