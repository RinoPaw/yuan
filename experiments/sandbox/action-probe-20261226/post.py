"""No new trials. Offline checks of the first observation under the stored posterior."""
import csv
from statistics import fmean
from collections import Counter
from itertools import product
def load(name):
    return list(csv.DictReader(open(name+'.csv')))
def key(r):
    return tuple(float(r[k]) for k in ('f','d','both','local','b'))
def mean(a,col='energy'):
    return fmean(float(v[col]) for v in a)
C={(key(r),float(r['angle'])):r for r in load('run/candidates')}
P={(key(r),r['policy']):r for r in load('run/policies')}
keys=sorted(k for k,z in P if z=='active')
L=fmean(float(r['floor']) for r in load('audit/history_bounds'))
planner={(float(r['f']),float(r['d'])):r['first'] for r in load('run/planning')}
rounded={(float(r['f']),float(r['angle'])):int(r['round01']) for r in load('run/sensor')}
A=[]
# From origin form one-time target using only posterior after the first tick (same as read).
# Public f,d, prior; tables are exactly the old direct costs, averaged over compatible worlds.
for g in (.01,5.,15.,30.,45.):
    a=[];matches=0;lock=0
    for k in keys:
        f,d,both,local,b=k
        beta=g if planner[(f,d)]=='E' else 90-g
        assert 0<beta<90
        row=C[k,beta];a.append(row)
        subset=[s for s in keys if s[:3]==k[:3]]
        assert len(subset)==6
        e,n=(mean([P[s,t] for s in subset]) for t in ('east','north'))
        pred='N' if n<e-1.e-12 else 'E'
        lock+=int(row['history'][1:]==pred*(len(row['history'])-1))
        matches+=int(pred==P[k,'active']['goal'])
    r=dict(tilt=g,cost=mean(a),headroom=mean(a)-L,full=mean(a,'full'),brake=mean(a,'brake'),
           same_goal=matches,lock_equivalent=lock,rounded_sep=sum(rounded[(k[0],float(r['angle']))] for r,k in zip(a,keys)),
           t4=sum(float(r['seconds'])<=4 for r in a),t6=sum(float(r['seconds'])<=6 for r in a),t8=sum(float(r['seconds'])<=8 for r in a))
    A.append(r);print(r)
with open('audit/tilts.csv','x',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(A[0]));w.writeheader();w.writerows(A)
for rt in ['greedy','tiny','active','read','masked']:
    print(rt,'max_t',max(float(P[k,rt]['seconds']) for k in keys),'cost Q',mean([P[k,rt] for k in keys],'models'))
print('blind direction evidence impact contingency')
print(Counter((P[k,'masked']['goal']!=P[k,'read']['goal'],round(float(P[k,'masked']['energy'])-float(P[k,'read']['energy']),9)>0) for k in keys))
print('cases of worst loss',sorted((float(P[k,'greedy']['energy'])-float(P[k,'active']['energy']),k) for k in keys)[:2])
print('oracle energy advantage',mean([P[k,'active'] for k in keys])-mean([P[k,'oracle'] for k in keys]))
