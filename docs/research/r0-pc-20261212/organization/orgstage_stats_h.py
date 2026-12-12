from orgstage_stats import read, save
from itertools import product
import statistics as st
from collections import defaultdict
S=defaultdict(list);Y=[]
snap,=read("h_origin")
pairs=[(-1,-1),*product([12,13,38,46],[10,49,54])]
T=(2048,8192,32768)
assert int(snap['hash'])==4532166043097397706
for b in range(64):
    stream=iter(read('h_block_'+str(b)))
    for k in range(b*64,(b+1)*64):
        rng={};ref={}
        for f,s in pairs:
            for u in T:
                r={x:int(y) for x,y in next(stream).items()}
                assert (r['k'],r['z'],r['f'],r['s'],r['u'])==(k,(12636001<<32)+k,f,s,u)
                assert int(snap['E'])+r['bathwork']+r['heat']==r['E']
                assert rng.setdefault(u,r['rng'])==r['rng']
                assert r['opps']>=r['success']>=0 and r['first38']<=u and r['first46']<=u
                net=r['fwd']-r['rev']
                for metric,val in dict(renew=int(r['success']>0),nsuccess=r['success'],nopp=r['opps'],net=net,rest=net-r['seven'],use46=int(r['first46']>0),use38=int(r['first38']>0)).items():
                    S[f,s,u,metric].append(val)
    assert next(stream,None)==None
def calc(f,s,u,m,ctrl,data):
    assert len(data)==4096
    mean=st.mean(data);h=1.959964*st.stdev(data)/64
    Y.append(dict(f=f,s=s,lag=u,metric=m,subtract=ctrl,n=len(data),mean=mean,lo=mean-h,hi=mean+h))
for (f,s,u,m),vals in S.items():
    calc(f,s,u,m,'none',vals)
    for c,d in [(-1,-1),(46,54)]:
        calc(f,s,u,m,f'{c}/{d}',[x-y for x,y in zip(vals,S[c,d,u,m])])
for u in T:
    calc(-1,-1,u,'use46-use38','none',[x-y for x,y in zip(S[-1,-1,u,'use46'],S[-1,-1,u,'use38'])])
save('hsummary',Y)
for y in Y:
    if y['lag']==32768 and (y['f']==-1 or y['s']==54 and y['f'] in (38,46)) and y['subtract']!='-1/-1':
        print(*list(y.values())[:5],*[round(y[z],6) for z in ('mean','lo','hi')])
