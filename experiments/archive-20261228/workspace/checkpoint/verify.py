"""Offline checks. No repository or compiler required."""
from pathlib import Path
import csv, json, itertools, hashlib
from collections import Counter,defaultdict
assert __debug__
def js(f):return json.loads(Path(f+'.json').read_text())
def rows(f):
 with open(f+'.csv',newline='') as file:return list(csv.DictReader(file))
def unpack(x):return format(int(x),'08o')[::-1]
def encode(v):return int(v[::-1],8)
def conj(s):return ''.join(A[int(s[int(i)])] for i in A)
def F(s):return [int(i)%4 for i in s[:5]]
expected=js('inputs');pairs=[(x['key'],x['file'],x['sha256']) for x in js('match')['results']]
assert len(pairs)==18 and sorted(pairs)==sorted((k,n,v) for k,t in expected.items() for n,v in t.items())
d=js('double');s=d['summary']
assert sum(len(v) for v in js('follow').values())==49
assert (s['B'],s['stock'],s['supplier'],s['both'],s['strict'])==(23,21,12,11,1)
assert [r['A'] for r in d['details'] if r['strict']]==[36991]
assert all(not r['new_reused'] for r in d['details'])
assert [r['new_parts'] for r in d['details'] if r['strict']]==[[41889]]
assert {r['A'] for r in d['details'] if r['known_candidates']}=={19269,23102,33362,33917,38556}
assert all(r['inventory'] for r in d['details'] if r['known_candidates'])
x=js('result')
assert len(x)==9 and sum(v['A']==v['P'] for v in x.values())==4
for k,n in [('original',9),('skip',0),('self',7)]:
 assert sum(v['arms'][k]['out']['at'] for v in x.values())==n
m=[v for v in rows('mediation') if v['swap'].isdigit()]
assert len(m)==60 and sum(v['exposed']=='0' for v in m)==4
assert sum(v['read_at']==v['write_at']=='0' and v['rescue_at']=='1' and v['flip']=='1' for v in m)==5
A='01254367';P='10567234';Q='10327654'
assert conj(P)==Q and conj(Q)==P
assert all(conj(conj(''.join(map(str,v))))==''.join(map(str,v)) for v in itertools.permutations(range(8)))
o={unpack(r['P']):r for r in rows('origin')}
assert len(o)==96 and all(F(v)==F(P) and unpack(r['prior'])==conj(v) for v,r in o.items())
assert [v for v,r in o.items() if r['same_cycle']=='True']==[P]
assert all(r['before_delta']=='0' and r['exposed']=='1' for r in o.values())
assert len([v for v,r in o.items() if r['alt_Q_live']])==12
g=defaultdict(dict);al=rows('all')
for r in al:
 v=r['variant'];n=int(r['mask'])
 assert n not in g[v] and F(v)==F(P)
 assert int(r['at'])==bool(int(r['empty'])*int(r['active'])*int(r['free']))
 g[v][n]=r
assert len(al)==768 and set(g)==set(o)
assert all(r==g[r['variant']][int(r['mask'])] for r in rows('side'))
groups=Counter()
for v,w in g.items():
 assert set(w)==set(range(8))
 assert w[0]['at']==o[v]['write_at'] and w[1]['at']==o[v]['rescue_at']
 z=''.join(w[n]['at'] for n in range(8))
 present=all(r['actual']=='7' and r['other']=='0' for r in w.values())
 groups[o[v]['flip'],z,present]+=1
 for n,r in w.items():
    for i,k in enumerate(['via_A','via_left','via_right']):
        if int(r['actual'])&(1<<i):assert unpack(r[k])==conj(P if n&(1<<i) else v)
print('18 SHA matches; 49 anchors; 9 cases; 60 swaps; 96 variants x 8 masks')
for key,n in groups.items():print(*key,n)
