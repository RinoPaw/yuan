"""Render the standalone N/O/P report from the archived tables and narrative."""
from mobile_stats import read,base
from html.parser import HTMLParser
from html import escape
def one(f,**fields):
    entry,=[d for d in read(f) if all(d[k]==str(v) for k,v in fields.items())]
    return entry
def pct(v):return f'{100*float(v):.3f}%'
def diff(v):return f'{100*float(v):+.3f}'.replace('-','−')
def est(r):return [diff(r['mean']),diff(r['lo'])+' 至 '+diff(r['hi'])]
def table(header,rows,high=-1):
    buf='<div class="wrap" tabindex="0"><table><thead><tr>'+''.join('<th scope="col">'+escape(i)+'</th>' for i in header)+'</tr></thead><tbody>'
    for j,r in enumerate(rows):
        assert len(r)==len(header)
        buf+=('<tr class="high">' if j==high else '<tr>')+''.join('<td>'+escape(str(i))+'</td>' for i in r)+'</tr>'
    return buf+'</tbody></table></div>'
def number(d,k):return f'{int(d[k]):,}'
title={'l':'第一批 L','m':'第二批 M'}
fix=[];causal=[];bars='';match=[]
for s,label in title.items():
    d=one('n_counts',study=s,bath=1,mode=3)
    o=one('o_counts',study=s,bath=1,mode=3)
    assert int(o['n'])==int(d['n'])
    assert (d['local'],d['fixG'],d['ctrl_joinG'],o['HR'],o['IR'])==dict(l=('4','1071','2588','3','2400'),m=('3','1106','2698','3','2487'))[s]
    fix.append([label]+[number(d,k) for k in 'n exit2 fix local fixG fixU fixR'.split()])
    n=lambda k:one('n_summary',study=s,bath=1,mode=k,metric='any')
    causal.append([label,number(d,'any')+' / '+number(d,'n'),pct(n(3)['mean']),pct(n(0)['mean'])]+est(n('delta')))
    bars+=f'<div class="panel {s}"><p><b>{label}</b>　驱动正常组，共 {number(o,"n")} 条。接手可在全场发生。</p>'
    for k,t in [('AR','始终活跃'),('CR','始终至少保持一处接触'),('HR','活跃或仍有接触，满足一项即可'),('IR','只要编号还在，就一直保留')]:
        rate=100*int(o[k])/int(o['n'])
        col=' hot' if k=='IR' else ''
        bars+=f'<div class="caption"><span>{t}</span><strong>{number(o,k)} 条 · {rate:.3f}%</strong></div><div class="track{col}"><span style="width:{rate:.7f}%"></span></div>'
    bars+='<p class="note">横条用全部分支作分母，满格为 100%。极小的比例请看数字。前两种要求各自独立，第三种允许两者交替。标记丢掉后仍可以重新获得。</p></div>'
    for g,typ,key in [('matched','全部可比','matches'),('exact','局部特征全同','ctrl_exact')]:
        r=one('o_'+g+'_summary',study=s,bath=1,metric='diffIR',mode=3)
        match.append([label,typ,number(d,key)]+est(r))
p=[]
for k,name in [('firstNeed','曾让别人的反应得以通过'),('back','曾重新接触'),('active','曾重新活跃'),('first','曾在别人的反应中提供支持'),('fresh','曾让新进入者的反应得以通过')]:
    get=lambda a:one('p_summary',layer='all',arm=a,bath=1,metric=k)
    p.append([name]+[pct(get(x)['mean']) for x in ['keep','other']]+est(get('delta')))
data=dict(FIX=table(['批次','全部','旧材料均退出','原地工作','原七边','移动接触','实际用燃料传递','必须有帮助才传递'],fix)+'<p class="note">每格为至少命中一次的分支数。原地工作不要求追溯起点。最后四列换用不同的追踪方式，工作地点不变。后两列均要求传递期间始终保持至少一处相互接触。</p>',
    CAUSAL=table(['批次','正常组原数','正常','暂时暂停','差值（百分点）','95% 区间'],causal),
    BARS=bars,
    MATCH=table(['仅凭编号保留','起点配对','可比分支','原起点减替代（百分点）','95% 区间'],match),
    P=table(['8,192 步内','原方向','另三向平均','差值','95% 区间'],p,0))
page='\n'.join((base/('mobile_'+k+'.html')).read_text(encoding='utf-8-sig') for k in ['top','bottom'])
for k,t in data.items():
    tag='@@'+k+'@@';assert page.count(tag)==1
    page=page.replace(tag,t)
assert all(k in page for k in ['25.429%','25.426%','+0.004','−0.180 至 +0.187','−0.487','+0.109','2,400','2,487','1,106']) and '@@' not in page
class Audit(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids=set();self.anchors=set();self.tags=[];self.sections=0
    def handle_starttag(self,t,attrs):
        a=dict(attrs)
        assert t not in ['script','iframe','link','img']
        if 'id' in a:
            assert a['id'] not in self.ids
            self.ids.add(a['id'])
        if 'for' in a:self.anchors.add(a['for'])
        if a.get('href','').startswith('#'):self.anchors.add(a['href'][1:])
        if t=='section':self.sections+=1
        if t not in ('input','meta','br'):self.tags.append(t)
    def handle_endtag(self,t):assert self.tags.pop()==t,t
v=Audit();v.feed(page);v.close()
assert not v.tags and v.ids==v.anchors and v.sections==7
dest=base/'yuan-mobile-20261212.html'
dest.write_text(page,encoding='utf8',newline='\n')
print('PASS verified metrics, sections, anchors, tags and report',dest.name,dest.stat().st_size)

