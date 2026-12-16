from contact_stats import read,base
from html.parser import HTMLParser
from pathlib import Path
def query(batch,metric,code,bath=1,t=262144):
    values=[r for r in cache[batch] if r['bath']==str(bath) and r['metric']==metric and r.get('layer','all')=='all' and r.get('code',r.get('mode'))==code and int(r.get('u',t))==t]
    r,=values
    return [float(r[k])*100 if r[k] else None for k in ('mean','lo','hi')]
cache={b:list(read(b+'_summary')) for b in 'ijlm'}
def f(x):return f'{x:+.3f}'.replace('-','−')
def table(rows):
    result=['<div class="scroll"><table><thead><tr><th>比较</th><th>对照</th><th>允许或保留</th><th>差值（百分点）</th><th>95% 区间</th></tr></thead><tbody>']
    for label,batch,metric,off,on,compare,a,highlight in rows:
        left=query(batch,metric,off,a)[0];right=query(batch,metric,on,a)[0]
        val,lo,hi=query(batch,metric,compare,a)
        assert abs(right-left-val)<1e-7
        cls='primary' if highlight else ''
        result.append(f'<tr class="{cls}"><td>{label}</td><td>{left:.3f}%</td><td>{right:.3f}%</td><td>{f(val)}</td><td>[{f(lo)}, {f(hi)}]</td></tr>')
    return ''.join(result)+'</tbody></table></div>'
ti=table([('I · 目标先用原燃料，驱动','i','first','10','20','A',1,1),('I · 同一项，平衡','i','first','10','20','A',3,0)])
tj=table([('I · 断开后首次接回，驱动','i','recover','11','10','B',1,0),('J · 首次接回，驱动','j','recover','00','11','total',1,1),('J · 首次接回，平衡','j','recover','00','11','total',3,0),('M · 首次接回，驱动','m','recover','0','3','delta',1,0)])
phase=table([('先只打开前段，接触时间占比','j','early','00','10','before',1,0),('再打开后段，接触时间占比','j','early','10','11','after',1,1),('两段都开减都关','j','early','00','11','total',1,0)])
tl=table([(l,'l',k,'0','3','delta',1,int(k=='success')) for k,l in [('adopt','目标由新材料接手'),('both','两格都由新材料接手'),('exit2','两块旧材料已退出'),('success','两块退出后新材料接手'),('wide','再要求附近接触从未全断')]])
tm=table([('L · 两格都换新，驱动','l','both','0','3','delta',1,0),('M · 两格都换新，驱动','m','both','0','3','delta',1,1),('M · 两格都换新，平衡','m','both','0','3','delta',3,0),('M · 旧材料退出后接手，驱动','m','success','0','3','delta',1,0)])
def chart():
    blocks=[]
    for t in [32768,65536,131072,262144]:
        both=query('l','both','3',1,t)[0]
        chain=query('l','chain','3',1,t)[0]
        blocks.append(f'<div class="clock"><b>{t:,} 步</b><div><span class="g">{both:.2f}%</span>　<span class="o">{chain:.2f}%</span><div style="width:{both*2.5:.4f}%"></div><div style="width:{chain*2.5:.4f}%"></div></div></div>')
    return ''.join(blocks)
def draw(r,b):
    text=[]
    for i,c in enumerate(r['pre'+b]):
        v=int(c,16);m='·PPPPAAAAFW'[v]
        label='I' if i==int(r['i']) else 'T' if i==int(r['t']) else ''
        cls='act' if 5<=v<=8 else 'res' if v>8 else 'plain'
        if label:cls+=' mark'
        arrow=f"<small>{'→↑←↓'[(v-1)%4]}</small>" if 1<=v<=8 else ''
        text.append(f'<span class="cell {cls}" title="{i} {label} {m}">{m}{arrow}</span>')
    q=float(r['q'+b])*100;u=float(r['u'])*100
    box='on' if b=='11' else 'off'
    desc='允许反应' if b=='11' else '临时暂停'
    action='转向获准，接上目标' if u<q else '转向未获准，本窗内未接回'
    return f'<div class="screen {box}"><div class="board">'+''.join(text)+f'</div><b>{desc}　{q:.2f}%</b><div class="meter"><span style="width:{q:.4f}%"></span><em style="left:{u:.4f}%"></em></div><p>随机数 {u/100:.3f}，{action}。</p></div>'
def examples():
    parts=[]
    for r in read('k_selected'):
        if r['bath']!='1':continue
        assert r['site']==r['i']=='18' and r['d']=='0' and r['direct']=='1'
        pos=r['result']=='help'
        cls='' if pos else 'neg'
        t='例一　反应帮助重接' if pos else '例二　反应妨碍重接'
        note='目标在上方。打开反应时，尝试转向前它处于活跃态。' if pos else '目标在左边。打开反应时，尝试转向前它恰好处于被动态。'
        name=r['result']
        parts.append(f'<div class="case {cls}"><h3>{t}</h3><p>{note}中心在第 18 格，目标在第 {r["t"]} 格。</p><input id="{name}" type="checkbox" checked><label for="{name}">允许指定位置反应</label>'+draw(r,'00')+draw(r,'11')+f'<small>种子 {r["seed"]} · 帧 {r["frame"]} · 重复 {r["rep"]} · 第 {r["change"]} 步</small></div>')
    return ''.join(parts)
html=''.join((base/f'contact_{k}.html').read_text(encoding='utf-8-sig') for k in ['top','bottom'])
for k,v in dict(TI=ti,TJ=tj,PHASE=phase,EXAMPLES=examples(),BARS=chart(),TL=tl,TM=tm,GIT='https://github.com/RinoPaw/yuan/blob/4bbb2dc5fcbabb2e02b8449d563e56d8a13cb08c/').items():html=html.replace('@@'+k+'@@',v)
class Test(HTMLParser):
    stack=[];ids=set();anchors=[];cells=0
    def handle_starttag(self,t,a):
        d=dict(a)
        if t not in ('br','meta','input'):self.stack.append(t)
        if 'id' in d:assert d['id'] not in self.ids;self.ids.add(d['id'])
        if 'for' in d:self.anchors.append(d['for'])
        if d.get('href','').startswith('#'):self.anchors.append(d['href'][1:])
        if d.get('class','').startswith('cell '):self.cells+=1
    def handle_endtag(self,t):assert t==self.stack.pop(),t
test=Test()
test.feed(html);test.close()
assert not test.stack and test.cells==256 and set(test.anchors)<=test.ids
assert '@@' not in html and '�' not in html and '−0.278' in html and '+0.098' in html and '84.600%' in html
(base/'yuan-contact-20261212.html').write_text(html,encoding='utf-8')
print('PASS',test.cells,len(html))

