"""Did these trajectories disambiguate scope? Observer only. No new policy or simulator calls."""
from math import hypot,radians,cos,sin
from itertools import product
from collections import Counter
from statistics import fmean
import csv
rows=[]
for r in csv.DictReader(open('run/policies.csv')):
    if r['policy'] not in ['active','greedy','tiny']:continue
    f,d=map(float,(r['f'],r['d']))
    truth=int(r['both']),int(r['local']),float(r['b'])
    H=list(product([0,1],[0,1],[.5,1.,2.]))
    x=y=u=v=0.
    ts=ta=None
    obs=[]
    def next_vel(state):
        both,local,b=state
        inside=(not local or x<b)
        vx=u*(.8-.001*hypot(u,v))+.4*ax*(f if inside else 1.)
        vy=v*(.8-.001*hypot(u,v))+.4*ay*(f if both and inside else 1.)
        return vx,vy
    for t,act in enumerate(r['history'],1):
        if act=='P':ax=cos(radians(float(r['angle'])));ay=sin(radians(float(r['angle'])))
        else:
            ax,ay=(6-x,-y) if act=='E' else (-x,d-y)
            n=hypot(ax,ay);ax/=n;ay/=n
        U,V=next_vel(truth)
        J=[h for h in H if hypot(next_vel(h)[0]-U,next_vel(h)[1]-V)<1e-10]
        if len(J)<len(H):obs.append(str(t)+'/'+str(len(J)))
        assert truth in J
        H=J;x+=U*.1;y+=V*.1;u,v=U,V
        if t==len(r['history']):continue
        if len(set(h[0] for h in H))==1 and ta is None:ta=t
        if len(set(h[1] for h in H))==1 and ts is None:ts=t
    assert ' '.join(obs)==r['evidence']
    rows.append({k:r[k] for k in ('policy','f','d','both','local','b','goal')}|dict(axis=ta,scope=ts,steps=len(r['history'])))
with open('audit/scope.csv','x',newline='') as z:
    w=csv.DictWriter(z,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
for s in ('active','greedy','tiny'):
    a=[r for r in rows if r['policy']==s]
    b=[r['scope'] for r in a if r['scope']]
    print(s,'axis first',sum(r['axis']==1 for r in a),'scope yes',len(b),'range',min(b),max(b),'time avg',fmean(b),
          'counts by goal',Counter((r['goal'],r['scope'] is not None) for r in a))
    if s=='active':
        print(Counter((r['d'],r['scope'] is not None) for r in a))
