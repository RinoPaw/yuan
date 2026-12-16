from contact_stats import read,save
from math import exp
from collections import Counter
def check0():
    data=list(read("i0"))
    data0={ (r["seed"],r["bath"]):r["hash"] for r in read("old_e")}
    assert len(data0)==len(data)==64
    assert {(r["seed"],r["bath"]):r["hash"] for r in data}==data0
    print('I0 64 histories matched')
    for a in '13':
        print(a,sum(int(r["both"]) for r in data if r["bath"]==a))
def checkK():
    def bond(x,y,d):
        if not (1<=x<=8 and 1<=y<=8):return 0
        if (x-1)%4==d or (y-1)%4==(d+2)%4:return 0
        return -25 if min(x,y)>4 else -13
    def turn(g,j,d):
        x=g[j]
        assert 1<=x<=8
        def e(x):
            return sum(bond(x,g[y],k) for k,y in enumerate([j+1,j-8,j-1,j+8]) if 0<=y<64 and abs(y%8-j%8)+abs(y//8-j//8)==1)
        return e(1+d+4*(x>4))-e(x)
    checks=Counter()
    rows=[]
    for r in read('k_cases'):
        if r['action']!='1':continue
        t=int(r['site']);d=int(r['d']);pick=float(r['u'])
        both=[]
        for m in ('00','11'):
            g=[int(v,16) for v in r['pre'+m]];after=[int(v,16) for v in r['post'+m]]
            de=turn(g,t,d)
            q=exp(min(0,-de/20))
            assert abs(q-float(r['q'+m]))<1e-12
            if pick<q:g[t]=d+1+4*(g[t]>4)
            assert after==g
            both.append(de)
        checks[r['bath'],r['result'],*both]+=1
        rows.append({**{k:r[k] for k in 'seed bath frame rep result direct who'.split()},'dE00':both[0],'dE11':both[1]})
    save("k_rotations",rows)
    print('K independently verified rotation probabilities',len(rows),checks)
if __name__=='__main__':check0();checkK()

