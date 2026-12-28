"""No network and no original archives needed. Check exported links and produce the table."""
import itertools, hashlib, json, csv
from pathlib import Path
assert __debug__
p=Path(__file__).resolve().parent
def load(name):return json.loads((p/(name+'.json')).read_bytes())
for h in ['before','crosscheck','diagnostic']:
    for line in (p/(h+'.sha256')).read_text().splitlines():
        digest,name=line.split()
        assert hashlib.sha256((p/name).read_bytes()).hexdigest()==digest
def stages(x,y):
    assert x['actor']==y['a'] and x['part']==y['b'] and x['ticks'][-1]==y['t']
    ta,tb,tc=x['ticks']
    assert x['birth_A']<ta<tb<tc
    assert all(e is None or e>tc for e in [x['exit_A'],x['exit_B']])
    assert all(v is None or v%4==a for v,a in zip(x['rules'],x['act_types']))
    r=x['rules'][0]
    options=[(r>>(j*3)&3,r>>(j*3+3)&3) for j in [1,3]]
    k=x['required_active'];g=x['required_free']
    assert k!=r%4 and k==x['rules'][1]%4==y['stock_k'] and (k,g) in options
    assert x['kind']==k*4+g and sorted(set(a for a,b in options))==y['types']
    assert x['other_active']==y['other_active']
    must_block=not y['remaining']
    assert must_block!=y['any_k']
    works=any((kk,g) in options and site==x['sites'][2] and qty>0 for site,kk,qty in y['remaining'])
    # Three-way classification concerns the immediate prestate with alternatives allowed.
    return '无可用活化材料' if must_block else ('同格可切换' if works else '未定')
def check():
    a=load('audit');b=load('reverse');alt=load('alternative')
    assert set(a)==set(b)==set(alt)==set(load('inputs'))
    broad=[]
    for key,result in a.items():
        c=result['counts'];d,events=b[key]
        assert all(d.get(j,0)==n for j,n in c.items()) and set(d)<=set(c)
        assert c['certain']==len(events)==len(alt[key]['items'])==len(result['hits'])
        assert len({e[0] for e in events})==result['distinct_A']
        assert len({e[1] for e in events})==result['distinct_B']
        assert key[-1]!='C' or c['different']==0
        for event,x,y in zip(events,result['hits'],alt[key]['items']):
            assert event==[x['actor'],x['part'],x['product'],x['ticks'][-1]]
            state=stages(x,y)
            broad.append([key,x['actor'],x['part'],*x['ticks'],x['act_types'][0],x['required_active'],
                   len(x['events_lines'])-2,x['current_partner']==x['part'],bool(x['other_active']),
                   y['prior_A_use'],state,x['lineage_lines'][1],x['events_lines'][0],x['events_lines'][-1],x['flux_line']])
    return broad
def combinatorics():
    # Two locations, three different sources. Enumerate all legal insertions,
    # moves and removals in up to six steps. Independently retain every microstate.
    # Below, each ledger has a set of alternative assignments of tokens to the two piles.
    current={(frozenset([((),())]),(0,0),(frozenset(),frozenset()))}
    checked=0
    for step in range(6):
        nxt=set()
        for configs,sizes,src in current:
            for j in (0,1):
                exact=frozenset(x for c in configs for x in c[j])
                assert exact==src[j];checked+=1
                for action in ('add','remove','move'):
                    if action!='add' and not sizes[j]:continue
                    s=list(src);n=list(sizes);states=set()
                    if action=='add':
                        k=step%3;s[j]=s[j]|{k};n[j]+=1
                    else:
                        n[j]-=1
                        if not n[j]:s[j]=frozenset()
                        if action=='move':s[1-j]=s[1-j]|src[j];n[1-j]+=1
                    for conf in configs:
                        for token in ([step%3] if action=='add' else conf[j]):
                            v=list(map(list,conf))
                            if action=='add':v[j].append(token)
                            else:v[j].remove(token)
                            if action=='move':v[1-j].append(token)
                            states.add(tuple(tuple(sorted(x)) for x in v))
                    nxt.add((frozenset(states),tuple(n),tuple(s)))
        current=nxt
    for configs,sizes,src in current:
        for j in (0,1):
            assert frozenset(x for c in configs for x in c[j])==src[j]
            checked+=1
    return checked
if __name__=='__main__':
    out=check()
    from collections import Counter
    print('links',len(out),'alternatives',Counter(x[12] for x in out))
    print('controls / restricted controls',sum(x[10] for x in out),sum(x[10] and x[12]=='无可用活化材料' for x in out))
    print('first use / restricted first use',sum(not x[11] for x in out),sum(not x[11] and x[12]=='无可用活化材料' for x in out))
    print('small-state exact marginal checks',combinatorics())
    if __import__('sys').argv[1:]==['--table']:
        with open(p/'cases.csv','x',newline='',encoding='utf-8-sig') as f:
            w=csv.writer(f);w.writerow(['分支','原成员A','部件B','组装B','B活化','A使用','A活化种类','B活化种类','搬运次数','B也是本次搭档','同格可做无关对照','A此前使用此种活化料次数','移除后允许另选方向与类别','组装B谱系行','活化事件行','消耗事件行','物质归源行'])
            w.writerows(out)
