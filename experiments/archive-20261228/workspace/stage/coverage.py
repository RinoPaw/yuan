"""After discovering a delayed placebo effect, inspect every equivalent-distance pair.
A fixed tape comparison is diagnostic only. Do not use it to choose future interventions."""
import itertools, sys, contextlib, io, json
from collections import Counter
with contextlib.redirect_stdout(io.StringIO()):
    from propagate import *
def dist(s,t):
    return [sum(a!=b for a,b in zip(s,t)),sum((int(a)^int(b)).bit_count() for a,b in zip(s,t))]
def signature(s):return [act(s),out(s,1),out(s,0)]
def effect(s):return [act(s)]+sorted([out(s,1),out(s,0)])
def detail(late):
    a,p=parents[late];c,=choices[late]
    live=Counter(A[i] for i in birth if birth[i]<birth[late]<death.get(i,8388608))
    past={A[i] for i in birth if birth[i]<birth[late]}
    candidates=[]
    for chars in itertools.permutations('01234567'):
        q=''.join(chars)
        if q==A[p] or signature(q)!=signature(A[p]):continue
        b=combine(A[a],q,c)
        assert b!=A[late]
        check=project(late,b)
        candidates.append(dict(q=q,b=b,seen=q in past,alive=live[q],different=effect(b)!=effect(A[late]),
            distance=dist(q,A[p])+dist(b,A[late]),result=check['status'],t=check.get('tick')))
    stats={}
    for field in ('all','seen','alive'):
        R=[v for v in candidates if field=='all' or v[field]]
        pairs=[(x,y) for x in R for y in R if x['different'] and not y['different'] and x['distance']==y['distance']]
        C=Counter((x['result'],y['result']) for x,y in pairs)
        stats[field]={'rules':len(R),'pairs':len(pairs),'target_sham':{' | '.join(k):v for k,v in C.items()},
            'sham_changed':len({y['q'] for x,y in pairs if y['result']=='changed'}),
            'sham_total':len({y['q'] for x,y in pairs}),
            'target_earlier':sum(x['result']==y['result']=='changed' and x['t']<y['t'] for x,y in pairs)}
    return dict(stats=stats,live_list=[v for v in candidates if v['alive']])
print(json.dumps({i:detail(i) for i in [35202,35297,39171]},separators=(',',':')))
