"""Verify the combinatorial identity for fixed C0 composition only. No world is run."""
import json, itertools
from pathlib import Path
assert __debug__
p=Path(__file__).resolve().parent
def get(n):return json.loads((p/(n+'.json')).read_bytes())
def unpack(x):return tuple((x>>(3*i))&7 for i in range(8))
def comp(x,y):return tuple(x[j] for j in y)
def kinds(x):return (x[1]%4,x[3]%4)
def prod(x):return (4*(x[1]%4)+x[2]%4,4*(x[3]%4)+x[4]%4)
def check():
    count=[0]*8
    for seq in itertools.permutations(range(8)):
        m=seq[0]
        if seq[m]%4!=m%4 and seq[m]%4 in kinds(seq):count[m]+=1
    assert count==[0,4320,1440,4320,1440,1440,1440,1440]
    assert sum(count)*28==11*40320
    print('permutation counts by first entry',count,'total',sum(count))
    data=get('audit');marg=get('alternative');tab=get('toolchain')
    rows=[]
    for k,cs in tab.items():
        for a,j,b,end,bt,ln,after,live,diff,other in cs:
            v=next(x for x in data[k]['hits'] if x['actor']==a and x['part']==b and x['product']==end)
            h=next(x for x in marg[k]['items'] if x['a']==a and x['b']==b)
            assert v['prior_partner']==j and v['lineage_lines'][3]==ln
            assert bt<v['ticks'][0] and diff==(v['act_types'][3]!=v['required_active'])
            rows.append((after,after and live,after and live and not h['any_k'],after and live and not h['any_k'] and not h['prior_A_use']))
    assert [len(rows)]+[sum(i) for i in zip(*rows)]==[9,7,4,3,1]
    d=get('example');e=next(h for h in data['64_S']['hits'] if h['actor']==25401)
    A,B,Z,P=map(unpack,e['rules'])
    assert comp(P,A)==B and prod(A)==(14,2) and A[0]%4==P[0]%4==1 and B[0]%4==3
    bio={r[3]:r for r in d['life'] if r[2]==1}
    assert bio[25814][5]==bio[26505][5]==bio[27740][5]==25401
    assert bio[26505][6]==25814
    assert [bio[j][0] for j in [25401,26505,27740,25814]]==e['lineage_lines']
    ev={r[0]:r for r in d['events']}
    path=[ev[j] for j in e['events_lines']]
    assert [r[2] for r in path]==[0,1,3]
    assert [(r[3],r[4],r[5]) for r in path]==[(773,774,3),(774,710,3),(774,710,3)]
    assert [r for r in d['flux'] if r[0]==25307][0][1:4]==[5182639,4951993,26505]
    w=next(h for h in data['64_S']['hits'] if h['actor']==22197)
    aa,bb,zz,pp=map(unpack,w['rules'])
    assert any(row[0]==22197 and row[-1]==0 for row in tab['64_S'])
    assert aa==pp and comp(aa,aa)==bb and aa[0]==3 and aa[3]==bb[0]==2
    assert 8 in prod(aa) and w['required_active']==2
    print('examples OK | 9 same maker | 7 new builds in window | 4 both present | 3 locally blocked | 1 first use')
if __name__=='__main__':check()
