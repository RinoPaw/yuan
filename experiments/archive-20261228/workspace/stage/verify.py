"""Offline consistency checks on the small exported tables. No archive required."""
from pathlib import Path
import json,csv,sys,hashlib
p=Path(__file__).resolve().parent
def get(name):return json.loads((p/(name+'.json')).read_text())
assert __debug__
for meta in ('analysis-lock.txt','followup-lock.txt'):
    for entry in (p/meta).read_text().splitlines():
        h,file=entry.split()
        assert hashlib.sha256((p/file).read_bytes()).hexdigest()==h
def apply(a,b,k):
    if k:a,b=b,a
    return ''.join(b[int(i)] for i in a)
def sig(s):return (int(s[0])%4,4*(int(s[1])%4)+int(s[2])%4,4*(int(s[3])%4)+int(s[4])%4)
def F(s):return sig(s)[:1]+tuple(sorted(sig(s)[1:]))
def dist(s,r):return [sum(a!=b for a,b in zip(s,r)),sum((int(a)^int(b)).bit_count() for a,b in zip(s,r))]
a=get('records');b=get('check_chains');u=get('sentinel')
for x,y in zip(a,b):
    assert x['L']==y['L']
    assert [x['pairs'][k][0] for k in ['ordered_match','old_exit_before_second','later_use_after_new_exit']]==y['counts'][:3]
    assert x['counts']['unique']+x['counts']['ambiguous']==x['counts']['with_partner']
    assert x['counts'].get('adjacent',0)==0
assert len(u)==11 and len({x['p'] for x in u})==8 and len({x['y'] for x in u})==10
assert sum(x['n_after'] for x in u)==11 and sum(v[1] for x in u for v in x['contrast'])==9
assert not any(x['used_new_after'] or x['activated_new_after'] for x in u)
rows=b[1]['chains']
for r in rows:
    P,A,B,R,Y=r['rules'];k=r['choice']
    assert apply(A,P,k)==B and apply(R,P,k)==Y
    assert sig(A)==sig(R) and F(B)!=F(Y)
    assert r['birth'][2]<r['birth'][3]<r['death'][1]<r['birth'][4]<r['death'][3]
    assert all(v[2]>r['death'][3] and v[4] in sig(B)[1:] for v in r['downstream'])
    assert r['a_or_b_in_ancestry']==[False,False]
    assert not r['used_distinct']
    assert all(list(sig(t))==f for t,f in zip(r['rules'],r['signatures']))
    assert r['pair']['local'] is None
    assert get('propagate')[str(r['ids'][-1])]['replace_with_earlier']['status']=='changed'
count=0;leaks=0
for r in rows:
    P,A,B,R,Y=r['rules'];k=r['choice']
    z=get('coverage')[str(r['ids'][-1])]
    for q in z['live_list']:
        assert sig(q['q'])==sig(P) and apply(R,q['q'],k)==q['b']
        assert q['different']==(F(Y)!=F(q['b']))
        assert q['distance']==dist(P,q['q'])+dist(Y,q['b'])
    pairs=[(t,f) for t in z['live_list'] for f in z['live_list'] if t['different'] and not f['different'] and t['distance']==f['distance']]
    assert len(pairs)==z['stats']['alive']['pairs']
    count+=len(pairs)
    leaks+=sum(f['result']=='changed' for t,f in pairs)
    assert all(t['t']==7586895 for t,f in pairs)
assert (count,leaks)==(5,4)
m=get('retrieval');assert m['max_delta']<1e-10 and m['n_prediction_checks']==207360
for win,block in m['outcomes'].items():
    for case,d in block.items():
        for j,item in enumerate(['long','short','base']):
            dx,l,h,w,t,f=d['gate_minus_ref'][item]
            assert w+t+f==48 and l<=dx<=h and abs(dx-(d['means_L_S_B_gate'][3]-d['means_L_S_B_gate'][j]))<2e-8
    for i,val in enumerate(block['all']['means_L_S_B_gate']):
        assert abs(val-sum(block[c]['means_L_S_B_gate'][i] for c in ('noise','patch','flip'))/3)<2e-8
assert m['outcomes']['24']['all']['gate_minus_ref']['short'][2]>0
print('PASS | 2 archives | 3 historical pairs | 11 post-exit assemblies | 5 candidate controls | 4 late differences | 11C summary consistent')
